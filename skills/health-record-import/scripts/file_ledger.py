"""Owner-bound JSON ledger. Standard library only. No connector or background writer."""
import argparse
from collections import defaultdict
from datetime import date, datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import uuid

FORMAT = 'file-ledger-v1'
FACTS = ('observations', 'clinical_entries', 'medication_orders', 'medication_use_events')
DATA = ('documents', *FACTS, 'corrections')
TABLES = ('imports', *DATA)
REVIEWED = ('user_confirmed', 'verified_from_source')
HERE = Path(__file__).resolve().parent
CONTRACT = json.loads((HERE.parent/'references/archive_tables.json').read_text(encoding='utf8'))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(',', ':')).encode('utf8')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def decode(raw):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), 'Duplicate JSON key')
        return dict(pairs)
    result = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique)
    encode(result)  # reject non-finite numbers
    return result


def read(path):
    require(path.is_file() and not path.is_symlink(), 'Missing or redirected file')
    return decode(path.read_bytes())


def fresh(path, raw):
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    require(path.read_bytes() == raw, 'Readback mismatch')


def now():
    return datetime.now(timezone.utc).isoformat()


def check_owner(value, owner):
    require(isinstance(owner, str) and owner.strip() and value == owner, 'Owner mismatch')


def initialize(folder, owner, tables=None):
    """Create a NEW private directory. Pass only separately verified migration tables."""
    check_owner(owner, owner)
    root = Path(folder)
    tables = {key: [] for key in TABLES} if tables is None else tables
    require(set(TABLES) <= tables.keys(), 'Incomplete base')
    for row in tables['imports']:
        check_owner(row['record_id'], owner)
    check_keys(tables)
    root.mkdir(mode=0o700)
    for part in ('tables', 'events', 'pages'):
        (root/part).mkdir(mode=0o700)
    base = dict(schema=FORMAT, record_id=owner, base_id='B-'+uuid.uuid4().hex,
                created_at=now(), tables={})
    for name, rows in tables.items():
        require(re.fullmatch('[a-z][a-z0-9_]*', name) and isinstance(rows, list), 'Invalid table')
        raw = encode(rows)
        fresh(root/'tables'/(name+'.json'), raw)
        base['tables'][name] = dict(count=len(rows), sha256=digest(raw))
    fresh(root/'base.json', encode(base))
    return base


def columns(name):
    return (CONTRACT['common_columns'] + ([] if name == 'documents' else CONTRACT['fact_columns'])
            + CONTRACT['tables'][name]['columns'])


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,126}', value) and '..' not in value


def valid_time(value):
    return isinstance(value, str) and datetime.fromisoformat(value).tzinfo is not None


def check_date(value, precision):
    if precision == 'unknown':
        return value is None
    if precision == 'datetime':
        return valid_time(value)
    sizes = {'year': 4, 'month': 7, 'day': 10}
    if not isinstance(value, str) or len(value) != sizes.get(precision):
        return False
    return date.fromisoformat(value + {'year': '-01-01', 'month': '-01', 'day': ''}[precision]).isoformat().startswith(value)


def check_keys(tables):
    for table in TABLES:
        key = 'import_id' if table == 'imports' else 'entry_id'
        ids = [row[key] for row in tables[table]]
        require(all(isinstance(i, str) and i.strip() for i in ids) and len(ids) == len(set(ids)),
                'Missing or duplicate base row ID')
    known = {row['import_id'] for row in tables['imports']}
    require(all(row['import_id'] in known for name in DATA for row in tables[name]), 'Unknown base import')


def active(tables, name):
    imports = {r['import_id'] for r in tables['imports']
               if r['state'] == 'committed' and r['ledger_readback_status'] == 'rows_verified'}
    return {r['entry_id']: r for r in tables[name]
            if r['record_status'] == 'active' and r['import_id'] in imports}


def effective(tables, name):
    rows = active(tables, name)
    excluded = set()
    for change in active(tables, 'corrections').values():
        if change['target_table'] != name or change['review_status'] not in REVIEWED:
            continue
        new = change['replacement_entry_id']
        if new is None or rows.get(new, {}).get('review_status') in REVIEWED:
            excluded.add(change['target_entry_id'])
    return {key: row for key, row in rows.items() if key not in excluded}


def apply_event(tables, event, owner, parent):
    """Validate a complete new operation before adding any rows to the in-memory state."""
    check_owner(event['record_id'], owner)
    op = event['operation_id']
    require(set(event) == {'schema','record_id','operation_id','parent','recorded_at','rows'}
            and event['schema'] == FORMAT and event['parent'] == parent and valid_id(op)
            and op.startswith('E-') and valid_time(event['recorded_at']), 'Invalid operation')
    rows = event['rows']
    require(isinstance(rows, dict) and rows and rows.keys() <= set(DATA)
            and all(isinstance(v, list) and v for v in rows.values()), 'Invalid row groups')
    old_ids = {r['entry_id'].casefold() for t in DATA for r in tables[t]}
    require(op.casefold() not in {r['import_id'].casefold() for r in tables['imports']}, 'Duplicate operation')
    added = defaultdict(list)
    docs = set(active(tables, 'documents'))
    orders = set(effective(tables, 'medication_orders'))
    corrected = set()
    replacements = set()
    for name in DATA:
        for item in rows.get(name, []):
            require(isinstance(item, dict) and item.keys() <= set(columns(name)), 'Unexpected field')
            for field, value in item.items():
                if field in ('size_bytes', 'page_order'):
                    require(value is None or type(value) is int and value >= 0, 'Invalid size or page')
                else:
                    require(value is None or isinstance(value, str) and value.strip(), 'Expected text or null')
            row = dict.fromkeys(columns(name))
            row.update(import_id=op, recorded_at=event['recorded_at'], record_status='active')
            row.update(item)
            key = row['entry_id']
            require(valid_id(key) and key.casefold() not in old_ids and row['import_id'] == op
                    and row['recorded_at'] == event['recorded_at'] and row['record_status'] == 'active'
                    and row['supersedes_entry_id'] is None, 'Invalid or reused row ID or state')
            old_ids.add(key.casefold())
            added[name].append(row)
            prefix = 'document' if name == 'documents' else 'issued' if name == 'observations' else None
            if prefix and (row[prefix+'_date'] is not None or row[prefix+'_date_precision'] is not None):
                require(check_date(row[prefix+'_date'], row[prefix+'_date_precision']), 'Invalid secondary date')
            if name == 'documents':
                require(row['storage_readback_status'] == 'bytes_verified' and row['remote_file_id']
                        and re.fullmatch('[0-9a-f]{64}', row['received_sha256'] or '')
                        and row['original_filename'], 'Original identity and verified bytes required')
                docs.add(key)
                continue
            require(row['review_status'] in CONTRACT['enums']['review_status']
                    and row['source_kind'] in CONTRACT['enums']['source_kind']
                    and isinstance(row['source_locator'], str) and row['source_locator'].strip()
                    and check_date(row['event_date'], row['event_date_precision']), 'Missing provenance or invalid date')
            if row['source_document_id'] is not None or row['source_kind'] == 'medical_document':
                require(row['source_document_id'] in docs, 'Unknown document')
            else:
                require(row['source_text'], 'Missing reported statement')
            if name == 'observations':
                for field in ('numeric_value', 'reference_low', 'reference_high'):
                    if row[field] is not None:
                        require(re.fullmatch(r'[+-]?[0-9]+(?:\.[0-9]+)?', row[field]), 'Invalid decimal')
                require(row['analyte_name_raw'] and row['raw_value'] not in (None, ''), 'Incomplete observation')
            elif name == 'clinical_entries':
                require(row['entry_kind'] and row['statement_raw'], 'Incomplete statement')
            elif name == 'medication_orders':
                require(row['brand_raw'] or row['inn_raw'], 'Missing ordered product')
                orders.add(key)
            elif name == 'medication_use_events':
                require(row['event_type'] in CONTRACT['enums']['medication_event_type']
                        and row['use_evidence'] in CONTRACT['enums']['use_evidence']
                        and (row['order_entry_id'] is None or row['order_entry_id'] in orders)
                        and (row['order_entry_id'] or row['product_identity_raw']), 'Missing medication evidence')
            else:
                target, table, new = row['target_entry_id'], row['target_table'], row['replacement_entry_id']
                require(table in FACTS and target in effective(tables, table) and target not in corrected
                        and row['reason_raw'] and row['correction_authority'] and row['review_status'] in REVIEWED
                        and 'replacement_entry_id' in item, 'Invalid correction')
                corrected.add(target)
                if new is not None:
                    require(new not in replacements and any(r['entry_id'] == new and r['review_status'] in REVIEWED
                            for r in added[table]), 'Replacement must be new and reviewed in this operation')
                    replacements.add(new)
    imp = dict.fromkeys(CONTRACT['tables']['imports']['columns'])
    imp.update(import_id=op, record_id=owner, recorded_at=event['recorded_at'], completed_at=event['recorded_at'],
               schema_version=CONTRACT['schema_version'], state='committed', ledger_readback_status='rows_verified',
               original_count=len(added['documents']), fact_count=sum(len(added[t]) for t in (*FACTS, 'corrections')),
               unresolved_count=sum(r['review_status'] not in REVIEWED for t in FACTS for r in added[t]))
    tables['imports'].append(imp)
    for name, items in added.items():
        tables[name].extend(items)


def load(folder, owner):
    root = Path(folder)
    base = read(root/'base.json')
    check_owner(base['record_id'], owner)
    require(base['schema'] == FORMAT and set(TABLES) <= base['tables'].keys(), 'Invalid base')
    for part in ('tables', 'events'):
        require((root/part).is_dir() and not (root/part).is_symlink() and
                (root/part).resolve() == root.resolve()/part, 'Missing or redirected directory')
    tables = {}
    for name, ref in base['tables'].items():
        require(re.fullmatch('[a-z][a-z0-9_]*', name), 'Invalid table name')
        path = root/'tables'/(name+'.json')
        require(not path.is_symlink(), 'Redirected table')
        raw = path.read_bytes()
        require(digest(raw) == ref['sha256'], 'Base table changed')
        tables[name] = decode(raw)
        require(len(tables[name]) == ref['count'], 'Row count mismatch')
    for row in tables['imports']:
        check_owner(row['record_id'], owner)
    check_keys(tables)
    by_parent = {}
    for path in (root/'events').iterdir():
        if path.name.lower() in ('desktop.ini', '.ds_store'):
            continue
        event = read(path)
        require(path.name == event['operation_id']+'.json' and event['parent'] not in by_parent,
                'Conflicting or misnamed event')
        by_parent[event['parent']] = event
    chain = {}
    head = base['base_id']
    while head in by_parent:
        event = by_parent.pop(head)
        apply_event(tables, event, owner, head)
        head = event['operation_id']
        chain[head] = digest(encode(event))
    require(not by_parent, 'Missing parent or disconnected event')
    state = dict(base_sha256=digest(encode(base)), head=head, events=chain)
    receipt = root/'checkpoint.json'
    if receipt.exists():
        saved = read(receipt)
        require(saved['base_sha256'] == state['base_sha256'] and saved['events'].items() <= chain.items(),
                'Checkpoint history mismatch')
    previous = root/'index.json'
    if previous.exists():
        old = read(previous)['state']
        require(old['base_sha256'] == state['base_sha256'] and old['events'].items() <= chain.items(),
                'Previously indexed history changed or disappeared')
    return tables, state


def append(folder, owner, event):
    root = Path(folder)
    lock = root/'.writer'
    lock.mkdir()
    try:
        tables, state = load(root, owner)
        key = event['operation_id']
        raw = encode(event)
        if key in state['events']:
            require(state['events'][key] == digest(raw), 'Operation ID conflict')
            return state
        apply_event(tables, event, owner, state['head'])
        temp = root/('write-'+uuid.uuid4().hex+'.tmp')
        fresh(temp, raw)
        dest = root/'events'/(key+'.json')
        if os.name == 'nt':
            os.rename(temp, dest)  # Windows rejects an existing destination
        else:
            os.link(temp, dest)  # atomic no-clobber on supported local filesystems
            temp.unlink()
        require(dest.read_bytes() == raw, 'Event readback mismatch')
        _, after = load(root, owner)
        require(after['head'] == key and after['events'][key] == digest(raw), 'Reconcile write')
        return after
    finally:
        lock.rmdir()


def build_index(folder, owner, *, verify_only=False):
    """Generate bounded pages. An interrupted rebuild never replaces the current index early."""
    root = Path(folder)
    tables, state = load(root, owner)
    spec = importlib.util.spec_from_file_location('portable_facts', HERE/'portable_facts.py')
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    pages = root/'pages'
    require(not pages.is_symlink() and pages.resolve() == root.resolve()/'pages', 'Redirected pages')
    if not verify_only:
        pages.mkdir(exist_ok=True)
    index = dict(schema='file-index-v1', record_id=owner, state=state, built_at=now(),
                 vocabulary_sha256=digest((HERE.parent/'references/search-aliases.json').read_bytes()),
                 sections={})
    corrections = active(tables, 'corrections')
    affected = defaultdict(list)
    for key, change in corrections.items():
        for field in ('target_entry_id', 'replacement_entry_id'):
            if change[field]:
                affected[change[field]].append(key)
    for name in DATA:
        current = effective(tables, name) if name in FACTS else active(tables, name)
        def terms(row):
            if name in FACTS:
                return tuple(helper.terms(name, row))
            keys = ('target_entry_id', 'replacement_entry_id') if name == 'corrections' else ('document_kind',)
            return tuple(str(row[k]).casefold() for k in keys if row[k])
        ordered = sorted(current.values(), key=lambda r: (terms(r), r.get('event_date') or '', r['entry_id']))
        section = dict(count=len(current), pages=[], by_term=defaultdict(list), by_id={})
        for start in range(0, len(ordered), 24):
            batch = ordered[start:start+24]
            number = len(section['pages'])
            for row in batch:
                section['by_id'][row['entry_id']] = number
                for term in terms(row):
                    hits = section['by_term'][term]
                    if not hits or hits[-1] != number:
                        hits.append(number)
            raw = encode(dict(table=name, rows=batch, corrections={r['entry_id']: affected[r['entry_id']]
                         for r in batch if r['entry_id'] in affected}))
            sha = digest(raw)
            path = pages/(sha+'.json')
            if not verify_only and not path.exists():
                fresh(path, raw)
            require(not path.is_symlink() and digest(path.read_bytes()) == sha, 'Damaged page')
            section['pages'].append(dict(path='pages/'+path.name, count=len(batch), sha256=sha))
        index['sections'][name] = section
    if verify_only:
        return index
    tmp = root/('index-'+uuid.uuid4().hex+'.tmp')
    fresh(tmp, encode(index))
    require(load(root, owner)[1] == state, 'Concurrent change during rebuild')
    checkpoint = root/('checkpoint-'+uuid.uuid4().hex+'.tmp')
    fresh(checkpoint, encode(state))
    os.replace(checkpoint, root/'checkpoint.json')
    os.replace(tmp, root/'index.json')
    require(read(root/'index.json') == index, 'Index readback failed')
    return index


def verify(folder, owner):
    tables, state = load(folder, owner)
    root = Path(folder)
    require(read(root/'checkpoint.json') == state, 'Stale checkpoint')
    idx = read(root/'index.json')
    check_owner(idx['record_id'], owner)
    require(idx['schema'] == 'file-index-v1' and idx['state'] == state and
            idx['vocabulary_sha256'] == digest((HERE.parent/'references/search-aliases.json').read_bytes()),
            'Stale index')
    expected_index = build_index(root, owner, verify_only=True)
    require(idx['state'] == expected_index['state'] and encode(idx['sections']) == encode(expected_index['sections']),
            'Wrong term, correction or page mapping')
    for name in DATA:
        section = idx['sections'][name]
        expected = effective(tables, name) if name in FACTS else active(tables, name)
        require(len(expected) == section['count'] == len(section['by_id']), 'Wrong index count')
        seen = set()
        for n, ref in enumerate(section['pages']):
            sha = ref['sha256']
            require(re.fullmatch('[0-9a-f]{64}', sha) and ref['path'] == 'pages/'+sha+'.json', 'Bad pointer')
            require(not (root/ref['path']).is_symlink(), 'Redirected page')
            raw = (root/ref['path']).read_bytes()
            require(digest(raw) == sha, 'Page checksum mismatch')
            page = decode(raw)
            require(page['table'] == name and len(page['rows']) == ref['count'], 'Invalid page')
            for row in page['rows']:
                key = row['entry_id']
                require(key not in seen and expected[key] == row and section['by_id'][key] == n, 'Wrong row')
                seen.add(key)
        require(seen == expected.keys(), 'Incomplete pages')
    return dict(verified=True, events=len(state['events']), tables=len(tables),
                visible={name: s['count'] for name, s in idx['sections'].items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('init', 'append', 'reindex', 'verify'))
    parser.add_argument('--folder', required=True, type=Path)
    parser.add_argument('--record-id', required=True)
    parser.add_argument('--event', type=Path)
    args = parser.parse_args()
    root = args.folder.resolve()
    require(root != HERE and HERE not in root.parents and
            not any((p/'.git').exists() or (p/'SKILL.md').exists() for p in (root, *root.parents)),
            'Use a private location outside source and skills')
    require((args.command == 'append') == bool(args.event), 'Only append takes an event')
    if args.command == 'init':
        initialize(root, args.record_id)
    elif args.command == 'append':
        append(root, args.record_id, read(args.event))
    if args.command != 'verify':
        build_index(root, args.record_id)
    print(json.dumps(verify(root, args.record_id)))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError, OverflowError):
        raise SystemExit('Not verified. Inspect private state and operation ID before any retry.') from None
