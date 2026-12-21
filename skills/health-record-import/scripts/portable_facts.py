"""Private, read-only projection. Return JSON bytes to the authorized host only."""
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from uuid import uuid4


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


labs = _load('lab_identity')
CONTRACT = json.loads((Path(__file__).resolve().parents[1] / 'references' /
                       'archive_tables.json').read_text(encoding='utf-8'))
KEYS = {'observations': ('analyte_name_raw',),
        'clinical_entries': ('entry_kind',),
        'medication_orders': ('brand_raw', 'inn_raw'),
        'medication_use_events': ('product_identity_raw',)}
OMIT = {'source_text', 'clinician_raw', 'prescriber_raw', 'organization_raw'}


CONCEPTS = json.loads((Path(__file__).resolve().parents[1] / 'references' /
                       'search-aliases.json').read_text(encoding='utf-8'))['concepts']


def _routes():
    result = {}
    for concept in CONCEPTS:
        values = {name.strip().casefold() for name in [*concept['labels'].values(), *concept['aliases']]}
        component = concept['id'].removeprefix('lab.')
        # Preserve the existing laboratory display families as additional routes only.
        values.update(name for name, pair in labs.ALIASES.items() if pair[0] == component)
        for name in values:
            if name in result:
                raise ValueError('Ambiguous private laboratory alias')
            result[name] = values | {concept['id']}
    return result


LAB_ROUTES = _routes()


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False,
                      separators=(',', ':')).encode('utf-8')


def terms(table, row):
    names = {row[k].strip().casefold() for k in KEYS[table] if row[k] and row[k].strip()}
    if table == 'observations':
        for name in tuple(names):
            names.update(LAB_ROUTES.get(name, ()))
            if name in labs.ALIASES:
                component, label = labs.ALIASES[name]
                names.update(key for key, pair in labs.ALIASES.items() if pair[0] == component)
                names.update((component, label.casefold()))
        if row['analyte_mapping_status'] == 'verified' and row['analyte_id']:
            names.add(row['analyte_id'].casefold())
    return tuple(sorted(names))


def project(connection, record_id, table):
    """Use one read transaction. The caller must authorize this owner's entire selected table."""
    if table not in KEYS or not connection.in_transaction:
        raise ValueError('Select one supported table in a read transaction')
    views = _load('generate_views')
    ledger = _load('sqlite_snapshot')
    ledger.check_owner(connection, record_id)
    committed = {row[0] for row in connection.execute(
        "SELECT import_id FROM imports WHERE state='committed' AND ledger_readback_status='rows_verified'")}
    if not committed:
        raise ValueError('No verified import')
    facts = views.accepted_rows(connection, table, committed)
    changes = [c for c in views.accepted_rows(connection, 'corrections', committed)
               if c['target_table'] == table]
    ids = {r['entry_id'] for r in facts}
    if not all(ids) or len(ids) != len(facts):
        raise ValueError('Missing or duplicate fact ID')
    rows = views.resolve_history(facts, changes, table)
    fields = (CONTRACT['common_columns'] + CONTRACT['fact_columns'] +
              CONTRACT['tables'][table]['columns'])
    affected = {c[key] for c in changes for key in ('target_entry_id', 'replacement_entry_id')}
    groups = defaultdict(list)
    for row in rows:
        item = {k: row[k] for k in fields if k not in OMIT}
        item['check_correction_history'] = row['entry_id'] in affected
        groups[terms(table, row)].append(item)

    header = dict(schema='private-facts-v1', snapshot=uuid4().hex, table=table,
                  as_of=datetime.now(timezone.utc).isoformat(), read_only=True)
    index = dict(header, ledger_fingerprint=ledger.fingerprint(connection),
                 count=len(rows), scope='active committed rows_verified after eligible corrections',
                 excluded_by_correction=len(facts)-len(rows), omitted_fields=sorted(OMIT), routes=[])
    pages = {}
    for names, items in sorted(groups.items()):
        items.sort(key=lambda r: (r['event_date'] or '', r['entry_id']))
        route = dict(terms=names, count=len(items), pages=[])
        for start in range(0, len(items), 32):
            name = f"facts-{header['snapshot']}-{len(pages)+1:04d}.json"
            batch = items[start:start+32]
            data = encode(dict(header, terms=names, rows=batch))
            pages[name] = data
            route['pages'].append(dict(file=name, count=len(batch), sha256=sha256(data).hexdigest()))
        index['routes'].append(route)
    return encode(index), pages


def build(db, record_id, table):
    """Return (index bytes, filename -> page bytes). No persistence or network access."""
    with _load('sqlite_snapshot').snapshot(db, record_id) as connection:
        return project(connection, record_id, table)


def lookup(index_bytes, read_page, term, *, expected_snapshot, table):
    """Read all matching pages using a trusted, owner-bound manifest and private resolver."""
    import re
    index = json.loads(index_bytes)
    if (not expected_snapshot or index['snapshot'] != expected_snapshot or index['table'] != table
            or table not in KEYS or index['schema'] != 'private-facts-v1'
            or sum(r['count'] for r in index['routes']) != index['count']):
        raise ValueError('Wrong or incomplete snapshot')
    query = term.strip().casefold()
    if not query:
        raise ValueError('Specify a nonempty term')
    found = []
    for route in index['routes']:
        if query not in route['terms']:
            continue
        before = len(found)
        for ref in route['pages']:
            name = ref['file']
            if not re.fullmatch(r'facts-[a-f0-9]{32}-[0-9]{4,}\.json', name):
                raise ValueError('Invalid page reference')
            data = read_page(name)
            if sha256(data).hexdigest() != ref['sha256']:
                raise ValueError('Page changed')
            page = json.loads(data)
            if (any(page[k] != index[k] for k in ('schema', 'snapshot', 'table', 'as_of'))
                    or page['terms'] != route['terms'] or len(page['rows']) != ref['count']):
                raise ValueError('Inconsistent page')
            found.extend(page['rows'])
        if len(found) - before != route['count']:
            raise ValueError('Incomplete route')
    if len({r['entry_id'] for r in found}) != len(found):
        raise ValueError('Duplicate fact')
    return dict(status='candidates' if found else 'no_matching_route', as_of=index['as_of'],
                table=table, snapshot=expected_snapshot, rows=found)
