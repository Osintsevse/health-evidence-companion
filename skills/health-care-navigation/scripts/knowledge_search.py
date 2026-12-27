"""Bounded offline lexical search of packaged project notes (Python stdlib only)."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
import unicodedata
from pathlib import Path

SCHEMA = 'knowledge-search-v1'
INDEX_ALGORITHM = '2026-10-18.1'
APPLICATION_ID = 1212500785
TOKEN = re.compile(r'[^\W_]+', re.UNICODE)
STOP_WORDS = set('a an the and or not no is are was were be been being do does did can could would should will may might how what which when where why who whom whose with without for from into onto about between of on in at to by as it its this that these those i we you my our your me us find locate explain interpret describe tell show give please start begin bundled packaged note notes module modules medical health information difference differs distinguish mean means'.split())
STOP_WORDS.update('\u043a\u0430\u043a \u0447\u0442\u043e \u0433\u0434\u0435 \u043f\u043e\u0447\u0435\u043c\u0443 \u0437\u0430\u0447\u0435\u043c \u043a\u043e\u0433\u0434\u0430 \u043a\u0430\u043a\u043e\u0439 \u043a\u0430\u043a\u0430\u044f \u043a\u0430\u043a\u0438\u0435 \u043a\u043e\u0442\u043e\u0440\u044b\u0439 \u043b\u0438 \u0436\u0435 \u0431\u044b \u043d\u0435 \u043d\u0438 \u0438 \u0438\u043b\u0438 \u0430 \u043d\u043e \u0432 \u0432\u043e \u043d\u0430 \u043e \u043e\u0431 \u043e\u0442 \u0434\u043e \u0438\u0437 \u0441 \u0441\u043e \u043f\u043e \u0437\u0430 \u0434\u043b\u044f \u043f\u0440\u0438 \u0431\u0435\u0437 \u0443 \u044d\u0442\u043e \u044d\u0442\u043e\u0442 \u044d\u0442\u0430 \u044d\u0442\u0438 \u043c\u043d\u0435 \u043c\u044b \u044f \u0432\u044b \u043e\u043d \u043e\u043d\u0430 \u043c\u043e\u0436\u043d\u043e \u043c\u043e\u0436\u0435\u0442 \u043d\u0443\u0436\u043d\u043e \u043d\u0443\u0436\u0435\u043d \u0435\u0441\u0442\u044c \u0431\u044b\u0442\u044c \u0431\u044b\u043b \u0431\u044b\u043b\u043e \u043f\u043e\u0436\u0430\u043b\u0443\u0439\u0441\u0442\u0430 \u043d\u0430\u0439\u0434\u0438 \u043d\u0430\u0439\u0442\u0438 \u043e\u0431\u044a\u044f\u0441\u043d\u0438 \u0440\u0430\u0441\u0441\u043a\u0430\u0436\u0438 \u043f\u043e\u043a\u0430\u0436\u0438 \u043e\u0442\u043b\u0438\u0447\u0438\u0442\u044c \u043e\u0442\u043b\u0438\u0447\u0430\u0435\u0442\u0441\u044f \u043e\u0442\u043b\u0438\u0447\u0430\u044e\u0442\u0441\u044f \u0437\u043d\u0430\u0447\u0438\u0442'.split())
STOP_WORDS.update('check checking verify understand \u043f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u043e\u0437\u043d\u0430\u0447\u0430\u0435\u0442'.split())


def _hash(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def expand_catalog(data):
    """Return the canonical fields before calculating evidence fingerprints."""
    if not isinstance(data, dict) or data.get('schema') != 'skill-source-catalog-v2':
        return data
    if data.get('medical_limits_default') != 'reading_status':
        raise ValueError('Unknown catalog field mapping')
    records = []
    for row in data['records']:
        if row.get('namespace') == 'medical' and 'limitations' not in row:
            row = {**row, 'limitations': row['reading_status']}
        records.append(row)
    result = {**data, 'schema': 'unified-source-catalog-v1', 'records': records}
    del result['medical_limits_default']
    return result


def _json(path, fallback):
    if not path.exists():
        return fallback
    data = json.loads(path.read_text(encoding='utf-8'))
    return expand_catalog(data) if path.name == 'source-catalog.json' else data


def discover_root():
    base = Path(__file__).resolve().parents[1]
    return base / 'references' if (base / 'references/knowledge-search-map.json').exists() else base


def _inputs(root):
    root = Path(root).resolve()
    mapping = root / 'knowledge-search-map.json'
    if mapping.exists():
        data = _json(mapping, {})
        if not isinstance(data, dict) or not isinstance(data.get('entries'), list):
            raise ValueError('Map requires an entries array')
        entries = data['entries']
    else:
        if not (root / 'knowledge/00_KNOWLEDGE_POLICY.md').is_file():
            raise ValueError('Expected canonical plugin root or installed references map')
        entries = [{'canonical_path': p.relative_to(root).as_posix(),
                    'local_path': p.relative_to(root).as_posix()}
                   for p in sorted((root / 'knowledge').rglob('*.md'))
                   if 'templates' not in p.relative_to(root).parts
                   and p.name not in {'01_SOURCE_MAP.md', 'SOURCES.md', 'CHANGELOG.md', 'QUALITY_REVIEW.md'}]
    result = []
    seen = set()
    for item in entries:
        if not isinstance(item, dict) or not all(isinstance(item.get(k), str) for k in ['canonical_path', 'local_path']):
            raise ValueError('Map entries require canonical_path and local_path strings')
        canonical = item['canonical_path']
        parts = Path(canonical).parts
        if ('\\' in canonical or ':' in canonical or canonical.startswith('/')
                or not canonical.startswith('knowledge/') or '..' in canonical.split('/')
                or not canonical.endswith('.md') or 'templates' in parts):
            raise ValueError('Map accepts canonical project Markdown notes only')
        path = (root / item['local_path']).resolve()
        if not path.is_relative_to(root) or not path.is_file() or canonical in seen:
            raise ValueError('Invalid, missing or duplicate mapped note')
        seen.add(canonical)
        result.append((canonical, path.read_text(encoding='utf-8')))
    return root, sorted(result)


def _metadata(root, name, default):
    for path in [root / 'knowledge' / name, root / name]:
        if path.exists():
            return _json(path, default)
    return default


def _snapshot(root):
    root, notes = _inputs(root)
    catalog = _metadata(root, 'source-catalog.json', {'records': []})
    policy = _metadata(root, 'clinical/source-use-policy.json', None)
    if policy is None:
        policy = _metadata(root, 'source-use-policy.json', {'rules': []})
    aliases = _metadata(root, 'search-aliases.json', {'groups': []})
    payload = [SCHEMA, INDEX_ALGORITHM, notes, catalog, policy, aliases]
    return root, notes, catalog, policy, aliases, _hash(json.dumps(payload, sort_keys=True, ensure_ascii=False))


def _sections(canonical, body):
    lines = body.splitlines(keepends=True)
    boundaries = [(0, 0, '(preamble)')]
    fence = None
    hierarchy = []
    counts = {}
    for i, line in enumerate(lines):
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = (token[0], len(token))
            elif token[0] == fence[0] and len(token) >= fence[1] and not line[marker.end():].strip():
                fence = None
            continue
        heading = re.match(r'^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if not fence and heading:
            boundaries.append((i, len(heading.group(1)), heading.group(2)))
    for j, (start, level, title) in enumerate(boundaries):
        end = boundaries[j + 1][0] if j + 1 < len(boundaries) else len(lines)
        text = ''.join(lines[start:end])
        if not text.strip():
            continue
        if level:
            hierarchy = [(n, t) for n, t in hierarchy if n < level] + [(level, title)]
        key = '/'.join(t for _, t in hierarchy) if level else title
        counts[key] = counts.get(key, 0) + 1
        sid = _hash(canonical + '\n' + key + '\n' + str(counts[key]))[:24]
        # Keep exact source line ranges; chunks break at line boundaries.
        chunk_start = start
        length = 0
        chunks = []
        for pos in range(start, end):
            if length and length + len(lines[pos]) > 6000:
                chunks.append((chunk_start, pos))
                chunk_start, length = pos, 0
            length += len(lines[pos])
        chunks.append((chunk_start, end))
        yield {'section_id': sid, 'parent_section_id': None, 'canonical_path': canonical,
               'heading': title, 'heading_path': [t for _, t in hierarchy], 'line_start': start + 1,
               'line_end': end, 'text': text, 'content_sha256': _hash(text), 'kind': 'section'}
        if len(chunks) > 1:
            for number, (a, b) in enumerate(chunks):
                chunk = ''.join(lines[a:b])
                yield {'section_id': sid + ':' + str(number), 'parent_section_id': sid,
                       'canonical_path': canonical, 'heading': title, 'heading_path': [t for _, t in hierarchy],
                       'line_start': a + 1, 'line_end': b, 'text': chunk,
                       'content_sha256': _hash(chunk), 'kind': 'chunk'}


def _connect(snapshot, index_path=None, rebuild=False):
    root, notes, catalog, policy, aliases, fingerprint = snapshot
    if index_path:
        path = Path(index_path).resolve()
        if (root / 'knowledge').exists():
            protected = path.is_relative_to(root) and not path.is_relative_to(root / 'dist')
        else:
            installation = root.parent if (root.parent / 'SKILL.md').exists() else root
            protected = path.is_relative_to(installation)
        if protected:
            raise ValueError('Index must be outside installed skills and source files; use a disposable cache or repository dist')
        existing = path.exists()
    else:
        existing = False
    previous = None
    if existing:
        previous = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
        try:
            if previous.execute('PRAGMA application_id').fetchone()[0] != APPLICATION_ID:
                raise ValueError('Refusing unrelated SQLite database')
            saved = previous.execute('SELECT schema_magic, fingerprint FROM metadata').fetchone()
            if saved is None or saved[0] != SCHEMA:
                raise ValueError('Unrecognized search cache schema')
            if not rebuild:
                if saved[1] != fingerprint:
                    raise ValueError('Stale index; run build explicitly')
                return previous
        except Exception:
            previous.close()
            raise
        previous.close()
    conn = sqlite3.connect(':memory:')
    try:
        conn.executescript('CREATE TABLE metadata(schema_magic TEXT, fingerprint TEXT); CREATE TABLE sections(id TEXT PRIMARY KEY, data TEXT); CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, heading, body, tokenize="unicode61 remove_diacritics 2");')
        conn.execute(f'PRAGMA application_id={APPLICATION_ID}')
        conn.execute('INSERT INTO metadata VALUES (?,?)', (SCHEMA, fingerprint))
        for canonical, text in notes:
            for section in _sections(canonical, text):
                conn.execute('INSERT INTO sections VALUES (?,?)', (section['section_id'], json.dumps(section, ensure_ascii=False)))
                if section['kind'] == 'chunk' or len(section['text']) <= 6000:
                    conn.execute('INSERT INTO search VALUES (?,?,?)',
                                 (section['section_id'], section['heading'].replace('\u0451', '\u0435').replace('\u0401', '\u0415'),
                                  _lexical_body(section['text']).replace('\u0451', '\u0435').replace('\u0401', '\u0415')))
        conn.commit()
        if index_path:
            handle, temporary = tempfile.mkstemp(prefix='.knowledge-search-', suffix='.sqlite', dir=path.parent)
            os.close(handle)
            try:
                destination = sqlite3.connect(temporary)
                try:
                    conn.backup(destination)
                finally:
                    destination.close()
                os.replace(temporary, path)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
        return conn
    except Exception:
        conn.close()
        raise


def build_index(root, index_path=None):
    snapshot = _snapshot(root)
    conn = _connect(snapshot, index_path, rebuild=True)
    count = conn.execute('SELECT count(*) FROM sections').fetchone()[0]
    conn.close()
    return {'schema': SCHEMA, 'fingerprint': snapshot[-1], 'sections': count, 'persistent': index_path is not None}


def _tokens(value):
    return TOKEN.findall(unicodedata.normalize('NFKC', value).casefold().replace('\u0451', '\u0435'))


def _lexical_body(text):
    # URL slugs identify a link, not an explanation of its clinical contents.
    return re.sub(r'https?://[^\s<>)]*', '', text)


def _ru_key(word):
    """A bounded suffix heuristic only for matching curated navigation aliases."""
    if not re.fullmatch(r'[\u0430-\u044f]{4,}', word):
        return None
    endings = ('\u044b\u0445','\u0438\u0445','\u044b\u043c','\u0438\u043c','\u0438\u044f\u043c\u0438','\u044f\u043c\u0438','\u0430\u043c\u0438','\u043e\u0433\u043e','\u0435\u043c\u0443','\u043e\u043c\u0443','\u044b\u043c\u0438','\u0438\u043c\u0438','\u0430\u044f','\u044f\u044f','\u044b\u0435','\u0438\u0435','\u044b\u0439','\u0438\u0439','\u043e\u0439','\u043e\u0435','\u0435\u0435','\u0443\u044e','\u044e\u044e','\u0430\u0445','\u044f\u0445','\u043e\u0432','\u0435\u0432','\u043e\u043c','\u0435\u043c','\u0430\u043c','\u044f\u043c','\u0435\u0439','\u0438\u044f','\u0438\u0438','\u0438\u044e','\u044b','\u0438','\u0430','\u044f','\u0443','\u044e','\u0435')
    return next((word[:-len(e)] for e in endings if word.endswith(e) and len(word)-len(e)>=4), word)


def _ru_phrase_key(value):
    words = value.split()
    if not words or not all(re.fullmatch(r'[\u0430-\u044f]+', word) for word in words):
        return None
    return tuple(_ru_key(word) or word for word in words)


def _navigation_requested(query, concepts):
    words = set(_tokens(query))
    variants = {value for concept in concepts for value in concept['variants']}
    if words & {'index','map','routing','catalog','catalogue','contents'} or 'table of contents' in variants:
        return True
    russian = {'\u043e\u0433\u043b\u0430\u0432\u043b\u0435\u043d\u0438\u0435','\u043a\u0430\u0442\u0430\u043b\u043e\u0433','\u043a\u0430\u0440\u0442\u0430','\u043c\u0430\u0440\u0448\u0440\u0443\u0442','\u0443\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c'}
    if any(_ru_key(w) == _ru_key(n) for w in words for n in russian):
        return True
    return bool(words & {'where','\u0433\u0434\u0435'} and variants & {'search','searching','psychology','health'})


def concept_index(aliases):
    """Exact navigation labels only. Identifiers do not establish assay equivalence."""
    result = {}
    seen = set()
    for record in aliases.get('concepts', []):
        key = record['id']
        if not re.fullmatch(r'lab\.[a-z][a-z0-9_]*', key) or key in seen or not record['context']:
            raise ValueError('Invalid or duplicate lab concept')
        seen.add(key)
        labels = record['labels']
        if set(labels) != {'en', 'ru', 'sr-Latn', 'sr-Cyrl'} or not isinstance(record['aliases'], list):
            raise ValueError('Missing concept language or aliases')
        values = [*labels.values(), *record['aliases']]
        if len(values) > 32 or any(not isinstance(v, str) or len(v) > 100 or
                                   not 1 <= len(_tokens(v)) <= 5 for v in values):
            raise ValueError('Invalid concept labels')
        variants = frozenset(' '.join(_tokens(v)) for v in values)
        for term in variants:
            if term in result:
                raise ValueError('Ambiguous lab concept')
            result[term] = variants
    return result


def _query_plan(query, aliases):
    if not isinstance(query, str) or len(query) > 500:
        raise ValueError('Query must be at most 500 characters')
    terms = _tokens(query)
    if not terms or len(terms) > 24:
        raise ValueError('Query must contain 1-24 tokens')
    groups = []
    for group in aliases.get('groups', []):
        if not isinstance(group, list) or not 1 <= len(group) <= 32:
            raise ValueError('Alias groups require 1-32 entries')
        if any(not isinstance(v, str) or len(v) > 100 for v in group):
            raise ValueError('Invalid navigation alias')
        groups.append(sorted(set(' '.join(_tokens(v)) for v in group if _tokens(v))))
    ru_groups = [{key for value in values if (key := _ru_phrase_key(value)) is not None} for values in groups]
    exact = concept_index(aliases)
    concepts, seen = [], set()
    position = 0
    while position < len(terms):
        found, consumed = [], 1
        for size in range(min(5, len(terms) - position), 0, -1):
            phrase = ' '.join(terms[position:position + size])
            phrase_key = _ru_phrase_key(phrase) if size > 1 else None
            found = [i for i, values in enumerate(groups) if phrase in values
                     or (phrase_key is not None and phrase_key in ru_groups[i])]
            extra = exact.get(phrase)
            if found or extra:
                consumed = size
                break
        term = ' '.join(terms[position:position + consumed])
        position += consumed
        if not extra and not found and consumed == 1 and _ru_key(term):
            found = [i for i, values in enumerate(groups)
                     if any(' ' not in v and _ru_key(v) == _ru_key(term) for v in values)]
        if not extra and not found and (term in STOP_WORDS or len(term) < 2):
            continue
        key = ('alias', *found) if found else ('literal', term)
        if extra:
            key = ('concept', extra)
        if key in seen:
            continue
        seen.add(key)
        variants = sorted({term, *(extra or ()), *(v for i in found for v in groups[i])})
        concepts.append({'term': term, 'variants': variants, 'expanded': bool(found or extra)})
    return concepts


def _expression(query, aliases):
    concepts = _query_plan(query, aliases)
    return ' OR '.join('(' + ' OR '.join('"' + v + '"' for v in c['variants']) + ')'
                       for c in concepts) or '"__no_search_terms__"'


def _coverage(section, concepts):
    words = ' ' + ' '.join(_tokens(section['heading'] + '\n' + _lexical_body(section['text']))) + ' '
    matched = [c['term'] for c in concepts if any(' ' + v + ' ' in words for v in c['variants'])]
    return matched, len(matched) / len(concepts) if concepts else 0.0


def _snippet(body, concepts):
    positions = [m.start() for c in concepts for v in c['variants']
                 for m in [re.search(r'(?<!\w)' + re.escape(v) + r'(?!\w)', body, re.I)] if m]
    start = max(0, min(positions) - 100) if positions else 0
    return start, min(len(body), start + 500)


def _provenance(section, snapshot):
    catalog, policy = snapshot[2], snapshot[3]
    records = {r['qualified_id']: r for r in catalog.get('records', [])}
    citation_text = re.sub(r'https?://\S+', '', section['text'])
    ids = set(re.findall(r'\b(?:medical|psychology):S\d+\b', citation_text))
    domain = 'psychology' if section['canonical_path'].startswith('knowledge/psychology/') else 'medical'
    ids.update(domain + ':' + sid for sid in re.findall(r'(?<![:\w])S\d+\b', citation_text))
    sources = []
    for sid in sorted(ids):
        record = records.get(sid, {'qualified_id': sid, 'reading_status': 'unknown'})
        pointer = _catalog_pointer(record, policy.get('rules', []))
        sources.append({**record, 'rights_rules': pointer['rights_rules'],
                        'unresolved_rule_ids': pointer['unresolved_rule_ids'],
                        'permission_inferred': False, 'rights_status': pointer['rights_status'],
                        'citation_scope': 'parent_section; citation presence is not claim support'})
    return sources


def _source_context(conn, section):
    if section['parent_section_id']:
        row = conn.execute('SELECT data FROM sections WHERE id=?', (section['parent_section_id'],)).fetchone()
        return json.loads(row[0])
    return section


def _source_summary(sources):
    summaries = []
    for source in sources[:3]:
        clipped = {}
        shortened = False
        for key, maximum in [('qualified_id', 40), ('title', 200), ('url', 700),
                             ('reading_status', 350), ('active_use', 40), ('limitations', 450), ('checked_on', 30)]:
            if key in source:
                value = str(source[key])
                clipped[key] = value[:maximum]
                shortened |= len(value) > maximum
        clipped.update(rights_status=source['rights_status'],
                       rights_rules=[{'id': rule['id'], 'action': rule.get('action'),
                                      'verified_permission_available': rule.get('verified_permission_available', False)}
                                     for rule in source['rights_rules']],
                       citation_scope=source['citation_scope'], permission_inferred=False,
                       metadata_truncated=shortened, full_metadata_source_id=source['qualified_id'])
        summaries.append(clipped)
    return {'sources': summaries, 'source_count': len(sources),
            'source_ids': [s['qualified_id'] for s in sources[:64]],
            'source_ids_truncated': len(sources) > 64, 'sources_truncated': len(sources) > 3,
            'source_metadata_level': 'bounded summary; use source command for a selected full record'}


def _range(section, text, start, end):
    first = section['line_start'] + text[:start].count('\n')
    last = section['line_start'] + text[:end].count('\n')
    if end > start and text[:end].endswith('\n'):
        last -= 1
    return {'char_start': start, 'char_end': end, 'line_start': first, 'line_end': max(first, last)}


def _search_one(root, query, limit=5, index_path=None):
    if not 1 <= limit <= 20:
        raise ValueError('limit must be 1-20')
    snapshot = _snapshot(root)
    expression = _expression(query, snapshot[4])
    concepts = _query_plan(query, snapshot[4])
    conn = _connect(snapshot, index_path)
    try:
        rows = conn.execute('SELECT id, bm25(search,0,5,1) AS rank FROM search WHERE search MATCH ? ORDER BY rank,id LIMIT 400', (expression,)).fetchall()
        candidates = []
        navigation_intent = _navigation_requested(query, concepts)
        pain = {c['term'] for c in concepts if 'pain' in c['variants']}
        for sid, rank in rows:
            section = json.loads(conn.execute('SELECT data FROM sections WHERE id=?', (sid,)).fetchone()[0])
            matched, coverage = _coverage(section, concepts)
            # Do not let a shared generic symptom crowd out other qualifiers
            # in either list before reciprocal rank fusion.
            if pain and len(concepts) > len(pain) and pain.issuperset(matched):
                continue
            bibliography = bool(re.search(r'^(?:source register|sources?|references?|bibliograph)', section['heading'], re.I))
            is_navigation = bool(re.search(r'INDEX|CURRICULUM|_MAP', Path(section['canonical_path']).name))
            navigation = not is_navigation if navigation_intent else is_navigation
            heading_coverage = _coverage({**section, 'text': ''}, concepts)[1]
            candidates.append((bibliography, navigation, coverage, heading_coverage, rank, sid, matched, section))
        candidates.sort(key=lambda row: (row[0], row[1], -row[2], -row[3], row[4], row[5]))
        results = []
        seen_parents = set()
        for bibliography, navigation, coverage, heading_coverage, rank, sid, matched, section in candidates:
            parent = section['parent_section_id'] or sid
            if parent in seen_parents:
                continue
            seen_parents.add(parent)
            provenance = _provenance(_source_context(conn, section), snapshot)
            body = section.pop('text')
            start, end = _snippet(body, concepts)
            results.append({**section, 'result_type': 'bibliographic_navigation' if bibliography else 'project_note', 'rank': rank,
                            'matched_terms': matched, 'lexical_coverage': coverage,
                            'unmatched_terms': [c['term'] for c in concepts if c['term'] not in matched],
                            'snippet': body[start:end], 'snippet_truncated': start > 0 or end < len(body),
                            'snippet_range': _range(section, body, start, end),
                            'evidence_status': 'not_appraised_by_search',
                            **_source_summary(provenance), 'reading_status': 'project_note; original-source access is separate'})
            if len(results) == limit:
                break
        return {'schema': SCHEMA, 'query': query, 'query_mode': 'lexical_concept_coverage_with_curated_aliases',
                'query_concepts': concepts, 'candidate_limit': 400,
                'ranking': 'navigation requests prefer indexes; other queries prefer content; exclude pain-only matches for qualified queries; then concept/heading coverage and BM25; no evidence confidence score',
                'fingerprint': snapshot[-1], 'results': results, 'permission_inferred': False}
    finally:
        conn.close()


def search(root, query, limit=5, index_path=None, alternate_queries=None):
    if not 1 <= limit <= 20:
        raise ValueError('limit must be 1-20')
    if not alternate_queries:
        return _search_one(root, query, limit, index_path)
    if not isinstance(alternate_queries, list) or len(alternate_queries) > 2:
        raise ValueError('Use at most two host-authored alternate queries')
    if any(not isinstance(value, str) for value in alternate_queries):
        raise ValueError('Alternate queries must be text')
    queries = list(dict.fromkeys([query, *alternate_queries]))
    batches = [_search_one(root, value, 20, index_path) for value in queries]
    if len({batch['fingerprint'] for batch in batches}) != 1:
        raise ValueError('Corpus changed between alternate queries; retry the search')
    fused = {}
    for query_index, batch in enumerate(batches):
        for rank, hit in enumerate(batch['results'], 1):
            identity = hit['parent_section_id'] or hit['section_id']
            entry = fused.setdefault(identity, {'hit': hit, 'score': 0.0, 'indices': [], 'best_rank': rank})
            entry['score'] += 1.0 / (60 + rank)
            entry['indices'].append(query_index)
            if rank < entry['best_rank']:
                entry['hit'], entry['best_rank'] = hit, rank
    ordered = sorted(fused.items(), key=lambda pair: (-pair[1]['score'], pair[0]))[:limit]
    return {'schema': SCHEMA, 'query': query, 'queries': queries,
            'query_mode': 'reciprocal_rank_fusion_of_host_authored_queries',
            'translation_generated_by_helper': False,
            'fingerprint': batches[0]['fingerprint'], 'permission_inferred': False,
            'results': [{**entry['hit'], 'fusion_score': entry['score'],
                         'matched_query_indices': entry['indices']} for _, entry in ordered],
            'ranking': 'RRF with constant 60 over bounded lexical lists; no evidence confidence score'}


def fetch(root, section_id, offset=0, max_chars=12000, index_path=None, expected_sha256=None):
    if not re.fullmatch(r'[a-f0-9]{24}(?::\d+)?', section_id):
        raise ValueError('Invalid section ID')
    if offset < 0 or not 1 <= max_chars <= 20000:
        raise ValueError('Invalid fetch bounds')
    snapshot = _snapshot(root)
    conn = _connect(snapshot, index_path)
    try:
        row = conn.execute('SELECT data FROM sections WHERE id=?', (section_id,)).fetchone()
        if row is None:
            raise ValueError('Unknown section ID')
        section = json.loads(row[0])
        if expected_sha256 is not None and section['content_sha256'] != expected_sha256:
            raise ValueError('Section changed since the search result; search again')
        provenance = _provenance(_source_context(conn, section), snapshot)
        text = section.pop('text')
        if offset > len(text):
            raise ValueError('Offset exceeds section length')
        end = min(len(text), offset + max_chars)
        return {**section, 'schema': SCHEMA, 'text': text[offset:end], 'offset': offset,
                'total_chars': len(text), 'truncated': end < len(text),
                'next_offset': end if end < len(text) else None,
                'text_range': _range(section, text, offset, end),
                'evidence_status': 'not_appraised_by_search',
                **_source_summary(provenance), 'permission_inferred': False}
    finally:
        conn.close()


def claim_rows(stats):
    """Use authored keys only. Missing locators stay explicit."""
    for panel in stats['prevention_panels']:
        key = 'prevention.' + panel['id']
        if 'values' in panel:
            context = {k: v for k, v in panel.items() if k != 'values'}
            for value in panel['values']:
                labels = [value[k] for k in ('exposure', 'model', 'population_stratum') if k in value]
                if len(labels) != 1 or not labels[0]:
                    raise ValueError('Missing or ambiguous claim key: ' + key)
                yield key + '.' + labels[0], {**context, 'value': value}
        else:
            yield key, panel
    for record in stats['geroscience_records']:
        yield record['record_id'], record
    yield 'mouse.remaining_vs_total', stats['mouse_denominator_example']


def _keyed(rows, key):
    result = {}
    for row in rows:
        if not row[key] or row[key] in result:
            raise ValueError('Missing or duplicate ' + key)
        result[row[key]] = row
    return result


def _digest(value):
    return _hash(json.dumps(value, sort_keys=True, ensure_ascii=True))


def review_digest(pin, claims, note, sources, readings):
    """Bind the selected authored group and all its named sources, independently of local paths."""
    sid = pin['source_id']
    heading = REVIEW_HEADINGS.get(sid, sid)
    sections = [s.strip() for s in note.split('\n## ') if s.startswith(heading + ' ')]
    if len(sections) != 1:
        raise ValueError('Missing or ambiguous evidence section: ' + sid)
    ids = {sid, *(d['source_id'] for d in pin['disagreements'])}
    return _digest([{k: v for k, v in pin.items() if k != 'sha256'}, sections[0],
                    [claims[key] for key in pin['claim_ids']],
                    [(sources[k], readings[k]) for k in sorted(ids)]])


# Only read known packet files. Reviewed groups must not fall back to unverified
# records when a manifest entry is removed or an ID changes.
GEROSCIENCE_REVIEWS = {
    'medical:S777': {'geroscience-1', 'geroscience-2'},
    'medical:S778': {'geroscience-3', 'geroscience-4'},
    'medical:S779': {'geroscience-5'},
    'medical:S780': {'geroscience-6'},
    'medical:S781': {'geroscience-7'},
    'medical:S782': {'geroscience-8', 'geroscience-9'},
    'medical:S783': {'geroscience-10'},
    'medical:S677': {'geroscience-11', 'geroscience-12'},
    'medical:S784': {'geroscience-13'},
}
OTHER_REVIEWS = {**GEROSCIENCE_REVIEWS, 'medical:S785': {'mouse.remaining_vs_total'}}
REVIEW_HEADINGS = {'medical:S785': 'R1.'}
REVIEW_RELATIONS = {'medical:S780': 'describes_plan', 'medical:S785': 'reports_inputs_for_derivation'}


def _longevity_claim_links(root, qualified_id=None, catalog=None, *, topic=None, claim_id=None):
    """Locate authored statistical links. A pin verifies continuity, not clinical validity."""
    root = Path(root)
    folder = root / 'knowledge' if (root / 'knowledge').is_dir() else root
    packet = folder / 'longevity'
    if not packet.is_dir():
        return {'scope': 'packet_unavailable', 'links': []}
    stats = _json(packet / 'statistics.json', {})
    review = _json(packet / 'claim-review.json', {})
    if review.get('schema') != 'statistical-claim-review-v2':
        raise ValueError('Missing or unsupported review manifest')
    pins = _keyed(review['reviews'], 'source_id')
    readings = _keyed(_json(packet / 'evidence-ledger.json', {})['records'], 'source_id')
    if catalog is None:
        catalog = _json(folder / 'source-catalog.json', {})
    sources = _keyed(catalog['records'], 'qualified_id')
    policy = _json(folder / 'clinical/source-use-policy.json', None)
    if policy is None:
        policy = _json(folder / 'source-use-policy.json', {})
    rules = policy.get('rules') or []
    notes = {name: (packet / name).read_text(encoding='utf-8')
             for name in ('10_PREVENTION_EVIDENCE.md', '20_GEROSCIENCE_EVIDENCE.md',
                          '30_RADICAL_EXTENSION_EVIDENCE.md')}
    for sid, ids in OTHER_REVIEWS.items():
        if set(pins.get(sid, {}).get('claim_ids', [])) != ids:
            raise ValueError('Missing or changed geroscience review: ' + sid)
    note_names = {sid: ('30_RADICAL_EXTENSION_EVIDENCE.md' if sid in REVIEW_HEADINGS else
                        '20_GEROSCIENCE_EVIDENCE.md' if sid in GEROSCIENCE_REVIEWS else
                        '10_PREVENTION_EVIDENCE.md') for sid in pins}
    claims = {}
    for key, row in claim_rows(stats):
        if not key or key in claims:
            raise ValueError('Missing or duplicate claim ID')
        claims[key] = row
    for sid, ids in OTHER_REVIEWS.items():
        if any(claims.get(key, {}).get('source_id') != sid for key in ids):
            raise ValueError('Changed geroscience claim group: ' + sid)
    digests = {sid: review_digest(pin, claims, notes[note_names[sid]], sources, readings)
               for sid, pin in pins.items()}
    links = []
    for key, record in claims.items():
        sid = record['source_id']
        pin = pins.get(sid, {})
        topics = pin.get('topic_ids', [])
        conflicts = [d for d in pin.get('disagreements', []) if d['claim_id'] == key]
        related = {sid, *(d['source_id'] for d in conflicts)}
        if qualified_id is not None and qualified_id not in related:
            continue
        if (topic is not None and topic not in topics) or (claim_id is not None and claim_id != key):
            continue
        if any(sources[s]['url'] != readings[s]['url'] for s in related):
            raise ValueError('Source URL differs from ledger: ' + key)
        source, reading = sources[sid], readings[sid]
        pointers = [_catalog_pointer(sources[s], rules) for s in sorted(related)]
        basis = pin.get('location_basis')
        if basis and basis['url'] != source['url']:
            pointers.append(_catalog_pointer({**source, 'url': basis['url']}, rules))
        held = not rules or any(p['rights_status'] == 'restricted' for p in pointers)
        stale = bool(pin) and (digests[sid] != pin.get('sha256') or key not in pin['claim_ids'])
        if not pin:
            stale = True
        location = record.get('source_location')
        status = ('policy_hold' if held else 'review_stale' if stale else 'locator_missing'
                  if not location else 'locator_recorded')
        visible = status == 'locator_recorded'
        links.append({'claim_id': key, 'source_id': sid, 'source_url': source['url'],
                      'title': reading['title'], 'version': pin.get('version'), 'topic_ids': topics,
                      'relation': pin.get('relation', 'recorded_in'),
                      'note_section': 'longevity/' + note_names[sid] + ' / ' + REVIEW_HEADINGS.get(sid, sid) if pin else None,
                      'location_basis': basis if visible else None,
                      'catalog_date': source['checked_on'], 'catalog_scope': source['reading_status'],
                      'source_location': location, 'checked_on': reading['checked_on'],
                      'location_checked_on': pin.get('location_checked_on'),
                      'location_check': 'stale' if stale else 'pinned' if pin else 'unverified',
                      'reading_scope': reading['reading_scope'], 'rights': reading['rights'],
                      'active_use': source['active_use'], 'permission_inferred': False,
                      'rights_rules': [rule for p in pointers for rule in p['rights_rules']],
                      'review_status': reading['review_status'], 'status': status,
                      'has_disagreement': bool(conflicts),
                      'disagreements': [{**d, 'url': sources[d['source_id']]['url']} for d in conflicts] if visible else [],
                      'record': record if visible else None})
    return {'scope': 'longevity/statistics.json only', 'links': links,
            'claims_fingerprint': _digest([stats, review, readings, digests, policy, catalog]),
            'display_rules': stats['display_rules'], 'permission_inferred': False}


def clinical_digest(value):
    return _hash(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')))


def clinical_claim_links(root, qualified_id=None, catalog=None, *, topic=None, claim_id=None):
    return _reviewed_claim_links(root, qualified_id, catalog, topic, claim_id, numbered=False)


def numbered_claim_links(root, qualified_id=None, catalog=None, *, topic=None, claim_id=None):
    """Read reviewed claims for numbered notes and selected longevity prose in a checkout."""
    return _reviewed_claim_links(root, qualified_id, catalog, topic, claim_id, numbered=True)


def _reviewed_claim_links(root, qualified_id, catalog, topic, claim_id, *, numbered):
    from datetime import date
    root = Path(root)
    if numbered and not (root / 'knowledge/clinical/navigation.json').is_file():
        return None
    folder = root / 'knowledge' if (root / 'knowledge').is_dir() else root
    clinical = folder / 'clinical' if (folder / 'clinical').is_dir() else folder
    if numbered:
        scope = 'numbered-claim-review.json'
        notes = folder
        prefix = ''
        filename = r'[0-9]{2}_[A-Z0-9_]+\.md'
        manifest = _json(folder / scope, None)
    else:
        scope = 'clinical/claim-review.json'
        notes = clinical
        prefix = 'clinical/'
        filename = r'[A-Z0-9_]+\.md'
        manifest = _json(clinical / 'claim-review.json', None)
    if manifest is None:
        return None
    if manifest.get('schema') != 'clinical-claim-review-v1':
        raise ValueError('Invalid clinical claim manifest')
    claims = _keyed(manifest['claims'], 'claim_id')
    if len(claims) != len(manifest['claims']) or not claims:
        raise ValueError('Empty or duplicate clinical claims')
    catalog = catalog if catalog is not None else _json(folder / 'source-catalog.json', {})
    records = _keyed(catalog['records'], 'qualified_id')
    policy = _json(clinical / 'source-use-policy.json', {})
    rules = policy.get('rules') or []
    known_topics = {row['id'] for row in _json(clinical / 'navigation.json', {})['topics']}
    links = []
    for key, claim in claims.items():
        topics = claim['topic_ids']
        module = claim['module']
        valid_module = re.fullmatch(filename, module) or (numbered and module in {
            'longevity/10_PREVENTION_EVIDENCE.md', 'longevity/30_RADICAL_EXTENSION_EVIDENCE.md',
            'longevity/50_RESEARCH_UPDATE.md', 'longevity/60_FUNCTION_AND_COGNITION.md',
        })
        if not topics or not set(topics) <= known_topics or not valid_module:
            raise ValueError('Invalid clinical claim route: ' + key)
        if not all(claim.get(field) for field in ('heading', 'applicability', 'passage_sha256', 'sources')):
            raise ValueError('Incomplete clinical claim: ' + key)
        source_ids = [source['source_id'] for source in claim['sources']]
        if len(set(source_ids)) != len(source_ids):
            raise ValueError('Duplicate clinical claim source: ' + key)
        if ((qualified_id is not None and qualified_id not in source_ids) or
                (topic is not None and topic not in topics) or (claim_id is not None and claim_id != key)):
            continue
        note = notes / module
        canonical_path = 'knowledge/' + prefix + module
        sections = [section for section in _sections(canonical_path, note.read_text(encoding='utf-8'))
                    if section['kind'] == 'section' and section['heading'] == claim['heading']] if note.is_file() else []
        passages = [paragraph.strip() for section in sections
                    for paragraph in re.split(r'\n\s*\n', section['text'].split('\n', 1)[-1])
                    if _hash(paragraph.strip()) == claim['passage_sha256']]
        stale = (len(sections) != 1 or len(passages) != 1 or
                 sections[0]['content_sha256'] != claim.get('section_sha256') or
                 clinical_digest({k: v for k, v in claim.items() if k != 'review_sha256'}) != claim.get('review_sha256'))
        start, end = claim.get('focus_start'), claim.get('focus_end')
        if not (type(start) is int and type(end) is int and 0 <= start < end):
            raise ValueError('Invalid clinical focus span: ' + key)
        stale |= bool(passages and end > len(passages[0]))
        held = not rules or policy.get('schema') != 'external-clinical-source-use-v1'
        conflict = False
        pointers = []
        reviewed_holds = []
        for source in claim['sources']:
            sid = source['source_id']
            if not all(source.get(field) for field in ('version', 'location', 'checked_on', 'limits',
                       'url', 'catalog_sha256', 'rights_sha256')) or source.get('relation') not in (
                       'supports', 'qualifies', 'conflicts', 'describes_plan', 'reports_inputs_for_derivation') or source.get('reading_depth') not in (
                       'primary_sections', 'abstract', 'indexed_primary_excerpt'):
                raise ValueError('Invalid clinical source review: ' + key)
            if not re.fullmatch(r'(medical|psychology):S\d{2,}', sid) or not source['url'].startswith('https://'):
                raise ValueError('Invalid qualified source or locator URL: ' + key)
            date.fromisoformat(source['checked_on'])
            verification = source.get('verification_status')
            if verification not in ('primary_locator_verified', 'historical_review_only'):
                raise ValueError('Invalid locator verification status: ' + key)
            if verification == 'primary_locator_verified':
                if (not source.get('verified_url', '').startswith('https://') or
                        not source.get('terms_url', '').startswith('https://') or not source.get('verified_location')):
                    raise ValueError('Missing verified locator URL: ' + key)
                if date.fromisoformat(source['verified_on']) < date.fromisoformat(source['checked_on']):
                    raise ValueError('Locator verification predates review: ' + key)
            source_start, source_end = source.get('focus_start'), source.get('focus_end')
            if not (type(source_start) is int and type(source_end) is int and
                    start <= source_start < source_end <= end):
                raise ValueError('Invalid source focus span: ' + key)
            if source.get('review_hold'):
                if (source['review_hold'] != 'policy_hold' or
                        not source.get('terms_url', '').startswith('https://') or not source.get('hold_reason')):
                    raise ValueError('Incomplete reviewed policy hold: ' + key)
                date.fromisoformat(source['terms_checked_on'])
                reviewed_holds.append({field: source[field] for field in
                                       ('source_id', 'review_hold', 'terms_url', 'terms_checked_on', 'hold_reason')})
            record = records.get(sid)
            if not record:
                stale = True
                continue
            pointers.extend([_catalog_pointer(record, rules), _catalog_pointer({**record, 'url': source['url']}, rules)])
            if source.get('verified_url'):
                pointers.append(_catalog_pointer({**record, 'url': source['verified_url']}, rules))
            stale |= clinical_digest(record) != source['catalog_sha256']
            stale |= clinical_digest(policy) != source['rights_sha256']
            conflict |= source['relation'] == 'conflicts'
        held |= any(pointer['rights_status'] == 'restricted' for pointer in pointers)
        status = 'policy_hold' if held or reviewed_holds else 'review_stale' if stale else 'conflict_hold' if conflict else 'locator_recorded'
        links.append({'claim_id': key, 'topic_ids': topics, 'module': prefix + module,
                      'canonical_path': canonical_path,
                      'section_id': sections[0]['section_id'] if status == 'locator_recorded' else None,
                      'section_sha256': sections[0]['content_sha256'] if status == 'locator_recorded' else None,
                      'source_id': source_ids[0] if len(source_ids) == 1 else None,
                      'note_section': claim['heading'], 'status': status,
                      'has_disagreement': conflict, 'permission_inferred': False,
                      'source_ids': source_ids, 'rights_rules': [rule for p in pointers for rule in p['rights_rules']],
                      'reviewed_policy_holds': reviewed_holds if not stale else [],
                      'review_stale': stale,
                      'record': claim if status == 'locator_recorded' else None,
                      'passage': passages[0] if status == 'locator_recorded' else None,
                      'focused_text': passages[0][start:end] if status == 'locator_recorded' else None,
                      'sources': [{**source, 'focused_text': passages[0][source['focus_start']:source['focus_end']]
                                   if status == 'locator_recorded' else None} for source in claim['sources']]
                                 if status in ('locator_recorded', 'conflict_hold') else []})
    return {'scope': scope, 'links': links,
            'claims_fingerprint': _digest([manifest, catalog, policy, links]), 'permission_inferred': False}


def claim_links(root, qualified_id=None, catalog=None, *, topic=None, claim_id=None, include_numbered=False):
    root = Path(root)
    statistical = _longevity_claim_links(root, qualified_id, catalog, topic=topic, claim_id=claim_id)
    clinical = clinical_claim_links(root, qualified_id, catalog, topic=topic, claim_id=claim_id)
    result = statistical
    if clinical is not None:
        if statistical['scope'] == 'packet_unavailable':
            result = clinical
        else:
            result = {**statistical, 'scope': 'longevity/statistics.json and clinical/claim-review.json',
                      'links': statistical['links'] + clinical['links'],
                      'claims_fingerprint': _digest([statistical['claims_fingerprint'], clinical['claims_fingerprint']])}
    if include_numbered:
        numbered = numbered_claim_links(root, qualified_id, catalog, topic=topic, claim_id=claim_id)
        if numbered is None:
            return {**result, 'numbered_packet_available': False}
        if result['scope'] == 'packet_unavailable':
            return {**numbered, 'numbered_packet_available': True}
        return {**result, 'scope': result['scope'] + ' and ' + numbered['scope'],
                'numbered_packet_available': True, 'links': result['links'] + numbered['links'],
                'claims_fingerprint': _digest([result['claims_fingerprint'], numbered['claims_fingerprint']])}
    return result


# Catalog vocabulary is intentionally separate from symptom aliases. Every
# significant term must match, including unfamiliar product or variant names.
_SOURCE_WORDS = (
    'test tests \u0430\u043d\u0430\u043b\u0438\u0437 \u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u0430\u043d\u0430\u043b\u0438\u0437\u044b \u0430\u043d\u0430\u043b\u0438\u0437\u043e\u0432 \u0442\u0435\u0441\u0442 \u0442\u0435\u0441\u0442\u044b analiza analize testovi \u0430\u043d\u0430\u043b\u0438\u0437\u0435 \u0442\u0435\u0441\u0442\u043e\u0432\u0438',
    'blood \u043a\u0440\u043e\u0432\u044c \u043a\u0440\u043e\u0432\u0438 krv krvi \u043a\u0440\u0432 \u043a\u0440\u0432\u0438',
    'urine \u043c\u043e\u0447\u0430 \u043c\u043e\u0447\u0438 \u043c\u043e\u0447\u0435 urin urina urinu mokra\u0107a mokra\u0107e mokra\u0107i mokraca mokrace mokraci \u0443\u0440\u0438\u043d \u0443\u0440\u0438\u043d\u0430 \u0443\u0440\u0438\u043d\u0443 \u043c\u043e\u043a\u0440\u0430\u045b\u0430 \u043c\u043e\u043a\u0440\u0430\u045b\u0435 \u043c\u043e\u043a\u0440\u0430\u045b\u0438',
    'hematuria haematuria \u0433\u0435\u043c\u0430\u0442\u0443\u0440\u0438\u044f \u0433\u0435\u043c\u0430\u0442\u0443\u0440\u0438\u0438 hematurija hematurije \u0445\u0435\u043c\u0430\u0442\u0443\u0440\u0438\u0458\u0430 \u0445\u0435\u043c\u0430\u0442\u0443\u0440\u0438\u0458\u0435',
    'sodium \u043d\u0430\u0442\u0440\u0438\u0439 \u043d\u0430\u0442\u0440\u0438\u044f natrijum natrijuma \u043d\u0430\u0442\u0440\u0438\u0458\u0443\u043c \u043d\u0430\u0442\u0440\u0438\u0458\u0443\u043c\u0430',
    'bilirubin \u0431\u0438\u043b\u0438\u0440\u0443\u0431\u0438\u043d \u0431\u0438\u043b\u0438\u0440\u0443\u0431\u0438\u043d\u0430 bilirubina',
    'immunoglobulin immunoglobulins \u0438\u043c\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d \u0438\u043c\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d\u044b \u0438\u043c\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d\u043e\u0432 imunoglobulin imunoglobulini imunoglobulina \u0438\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d \u0438\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d\u0438 \u0438\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d\u0430',
    'iron \u0436\u0435\u043b\u0435\u0437\u043e \u0436\u0435\u043b\u0435\u0437\u0430 gvo\u017e\u0111e gvo\u017e\u0111a gvozdje gvozdja \u0433\u0432\u043e\u0436\u0452\u0435 \u0433\u0432\u043e\u0436\u0452\u0430',
    'ferritin \u0444\u0435\u0440\u0440\u0438\u0442\u0438\u043d \u0444\u0435\u0440\u0440\u0438\u0442\u0438\u043d\u0430 feritin feritina \u0444\u0435\u0440\u0438\u0442\u0438\u043d \u0444\u0435\u0440\u0438\u0442\u0438\u043d\u0430',
    'a1c hba1c',
    'tsh \u0442\u0442\u0433 \u0442\u0441\u0445',
    'pressure \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u044f \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0438 pritisak pritiska pritisku \u043f\u0440\u0438\u0442\u0438\u0441\u0430\u043a \u043f\u0440\u0438\u0442\u0438\u0441\u043a\u0430 \u043f\u0440\u0438\u0442\u0438\u0441\u043a\u0443',
    'monitoring \u043c\u043e\u043d\u0438\u0442\u043e\u0440\u0438\u043d\u0433 \u043c\u043e\u043d\u0438\u0442\u043e\u0440\u0438\u043d\u0433\u0430 pra\u0107enje pra\u0107enja pracenje pracenja \u043f\u0440\u0430\u045b\u0435\u045a\u0435 \u043f\u0440\u0430\u045b\u0435\u045a\u0430',
    'home \u0434\u043e\u043c\u0430 \u0434\u043e\u043c\u0430\u0448\u043d\u0438\u0439 \u0434\u043e\u043c\u0430\u0448\u043d\u0435\u0433\u043e ku\u0107no ku\u0107nog kucno kucnog ku\u0107i kuci \u043a\u0443\u045b\u043d\u043e \u043a\u0443\u045b\u043d\u043e\u0433 \u043a\u0443\u045b\u0438',
    'low \u043d\u0438\u0437\u043a\u043e\u0435 \u043d\u0438\u0437\u043a\u043e\u0433\u043e \u043d\u0438\u0437\u043a\u043e\u043c nizak niskog niskom \u043d\u0438\u0437\u0430\u043a \u043d\u0438\u0441\u043a\u043e\u0433 \u043d\u0438\u0441\u043a\u043e\u043c',
    'high \u0432\u044b\u0441\u043e\u043a\u043e\u0435 \u0432\u044b\u0441\u043e\u043a\u043e\u0433\u043e \u0432\u044b\u0441\u043e\u043a\u043e\u043c visok visokog visokom \u0432\u0438\u0441\u043e\u043a \u0432\u0438\u0441\u043e\u043a\u043e\u0433 \u0432\u0438\u0441\u043e\u043a\u043e\u043c',
    'observation observations \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u0435 \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u044f opservacija opservacije \u043e\u043f\u0441\u0435\u0440\u0432\u0430\u0446\u0438\u0458\u0430 \u043e\u043f\u0441\u0435\u0440\u0432\u0430\u0446\u0438\u0458\u0435',
    'provenance \u043f\u0440\u043e\u0438\u0441\u0445\u043e\u0436\u0434\u0435\u043d\u0438\u0435 \u043f\u0440\u043e\u0438\u0441\u0445\u043e\u0436\u0434\u0435\u043d\u0438\u044f poreklo porekla \u043f\u043e\u0440\u0435\u043a\u043b\u043e \u043f\u043e\u0440\u0435\u043a\u043b\u0430',
    'statin statins \u0441\u0442\u0430\u0442\u0438\u043d \u0441\u0442\u0430\u0442\u0438\u043d\u044b \u0441\u0442\u0430\u0442\u0438\u043d\u043e\u0432 \u0441\u0442\u0430\u0442\u0438\u043d\u0430\u043c\u0438 statini statina \u0441\u0442\u0430\u0442\u0438\u043d\u0438 \u0441\u0442\u0430\u0442\u0438\u043d\u0430',
    'depression \u0434\u0435\u043f\u0440\u0435\u0441\u0441\u0438\u044f \u0434\u0435\u043f\u0440\u0435\u0441\u0441\u0438\u0438 depresija depresije \u0434\u0435\u043f\u0440\u0435\u0441\u0438\u0458\u0430 \u0434\u0435\u043f\u0440\u0435\u0441\u0438\u0458\u0435',
    'diet dietary \u0434\u0438\u0435\u0442\u0430 \u0434\u0438\u0435\u0442\u044b ishrana \u0438\u0441\u0445\u0440\u0430\u043d\u0430',
    'mediterranean \u0441\u0440\u0435\u0434\u0438\u0437\u0435\u043c\u043d\u043e\u043c\u043e\u0440\u0441\u043a\u0430\u044f \u0441\u0440\u0435\u0434\u0438\u0437\u0435\u043c\u043d\u043e\u043c\u043e\u0440\u0441\u043a\u043e\u0439 mediteranska \u043c\u0435\u0434\u0438\u0442\u0435\u0440\u0430\u043d\u0441\u043a\u0430',
    'smoking \u043a\u0443\u0440\u0435\u043d\u0438\u0435 \u043a\u0443\u0440\u0435\u043d\u0438\u044f \u043a\u0443\u0440\u0435\u043d\u0438\u0438 pu\u0161enje pusenje \u043f\u0443\u0448\u0435\u045a\u0435',
    'alcohol \u0430\u043b\u043a\u043e\u0433\u043e\u043b\u044c \u0430\u043b\u043a\u043e\u0433\u043e\u043b\u044f alkohol \u0430\u043b\u043a\u043e\u0445\u043e\u043b',
    'evidence \u0434\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c\u043d\u0430\u044f \u0434\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c\u043d\u043e\u0439 dokazi \u0434\u043e\u043a\u0430\u0437\u0438',
    'practice practices \u043f\u0440\u0430\u043a\u0442\u0438\u043a\u0430 \u043f\u0440\u0430\u043a\u0442\u0438\u043a\u0438 praksa \u043f\u0440\u0430\u043a\u0441\u0430',
    'psychology \u043f\u0441\u0438\u0445\u043e\u043b\u043e\u0433\u0438\u044f \u043f\u0441\u0438\u0445\u043e\u043b\u043e\u0433\u0438\u0438 psihologija \u043f\u0441\u0438\u0445\u043e\u043b\u043e\u0433\u0438\u0458\u0430',
    'classification \u043a\u043b\u0430\u0441\u0441\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f \u043a\u043b\u0430\u0441\u0441\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0438 klasifikacija \u043a\u043b\u0430\u0441\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u0458\u0430',
    'terminology \u0442\u0435\u0440\u043c\u0438\u043d\u043e\u043b\u043e\u0433\u0438\u044f \u0442\u0435\u0440\u043c\u0438\u043d\u043e\u043b\u043e\u0433\u0438\u0438 terminologija \u0442\u0435\u0440\u043c\u0438\u043d\u043e\u043b\u043e\u0433\u0438\u0458\u0430',
    'icd \u043c\u043a\u0431 mkb',
    'who \u0432\u043e\u0437 szo \u0441\u0437\u043e',
    'register registry registries \u0440\u0435\u0435\u0441\u0442\u0440 \u0440\u0435\u0435\u0441\u0442\u0440\u0430 \u0440\u0435\u0435\u0441\u0442\u0440\u0435 \u0440\u0435\u0433\u0438\u0441\u0442\u0440 registar registra registru \u0440\u0435\u0433\u0438\u0441\u0442\u0430\u0440 \u0440\u0435\u0433\u0438\u0441\u0442\u0440\u0430 \u0440\u0435\u0433\u0438\u0441\u0442\u0440\u0443',
    'medicine medicines drug drugs \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u0435\u043d\u043d\u044b\u0445 \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u043e \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u0430 \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432 \u043f\u0440\u0435\u043f\u0430\u0440\u0430\u0442 \u043f\u0440\u0435\u043f\u0430\u0440\u0430\u0442\u043e\u0432 lek leka lekova lekovi \u043b\u0435\u043a \u043b\u0435\u043a\u0430 \u043b\u0435\u043a\u043e\u0432\u0430 \u043b\u0435\u043a\u043e\u0432\u0438',
    'serbia serbian \u0441\u0435\u0440\u0431\u0438\u044f \u0441\u0435\u0440\u0431\u0438\u0438 \u0441\u0435\u0440\u0431\u0441\u043a\u0438\u0439 \u0441\u0435\u0440\u0431\u0441\u043a\u043e\u0433\u043e srbija srbije srbiji srpski \u0441\u0440\u0431\u0438\u0458\u0430 \u0441\u0440\u0431\u0438\u0458\u0435 \u0441\u0440\u0431\u0438\u0458\u0438 \u0441\u0440\u043f\u0441\u043a\u0438',
    'national \u043d\u0430\u0446\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0439 \u043d\u0430\u0446\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u043e\u0433\u043e nacionalni nacionalnog \u043d\u0430\u0446\u0438\u043e\u043d\u0430\u043b\u043d\u0438 \u043d\u0430\u0446\u0438\u043e\u043d\u0430\u043b\u043d\u043e\u0433',
    'scale scales \u0448\u043a\u0430\u043b\u0430 \u0448\u043a\u0430\u043b\u044b \u0448\u043a\u0430\u043b \u0448\u043a\u0430\u043b\u0435 skala skale \u0441\u043a\u0430\u043b\u0430 \u0441\u043a\u0430\u043b\u0435',
    'type types \u0442\u0438\u043f \u0442\u0438\u043f\u0430 \u0442\u0438\u043f\u044b \u0442\u0438\u043f\u043e\u0432 \u0442\u0438\u043f\u0430\u0445 tip tipa tipovi vrste vrsta \u0442\u0438\u043f\u043e\u0432\u0438 \u0432\u0440\u0441\u0442\u0435 \u0432\u0440\u0441\u0442\u0430',
    'method methods \u043c\u0435\u0442\u043e\u0434 \u043c\u0435\u0442\u043e\u0434\u0430 \u043c\u0435\u0442\u043e\u0434\u044b \u043c\u0435\u0442\u043e\u0434\u0430\u0445 metod metode \u043c\u0435\u0442\u043e\u0434\u0435',
    'guide \u0440\u0443\u043a\u043e\u0432\u043e\u0434\u0441\u0442\u0432\u043e \u0440\u0443\u043a\u043e\u0432\u043e\u0434\u0441\u0442\u0432\u0435 vodi\u010d vodic \u0432\u043e\u0434\u0438\u0447',
    'penetrance \u043f\u0435\u043d\u0435\u0442\u0440\u0430\u043d\u0442\u043d\u043e\u0441\u0442\u044c \u043f\u0435\u043d\u0435\u0442\u0440\u0430\u043d\u0442\u043d\u043e\u0441\u0442\u0438 penetrantnost penetrantnosti \u043f\u0435\u043d\u0435\u0442\u0440\u0430\u043d\u0442\u043d\u043e\u0441\u0442',
    'reduced incomplete \u0441\u043d\u0438\u0436\u0435\u043d\u043d\u0430\u044f \u0441\u043d\u0438\u0436\u0435\u043d\u043d\u043e\u0439 \u043d\u0435\u043f\u043e\u043b\u043d\u0430\u044f \u043d\u0435\u043f\u043e\u043b\u043d\u043e\u0439 \u0441\u043e\u043a\u0440\u0430\u0449\u0435\u043d\u043d\u0430\u044f \u0441\u043e\u043a\u0440\u0430\u0449\u0435\u043d\u043d\u043e\u0439 smanjena smanjene nepotpuna nepotpune \u0441\u043c\u0430\u045a\u0435\u043d\u0430 \u0441\u043c\u0430\u045a\u0435\u043d\u0435 \u043d\u0435\u043f\u043e\u0442\u043f\u0443\u043d\u0430 \u043d\u0435\u043f\u043e\u0442\u043f\u0443\u043d\u0435',
    'expressivity \u044d\u043a\u0441\u043f\u0440\u0435\u0441\u0441\u0438\u0432\u043d\u043e\u0441\u0442\u044c \u044d\u043a\u0441\u043f\u0440\u0435\u0441\u0441\u0438\u0432\u043d\u043e\u0441\u0442\u0438 ekspresivnost ekspresivnosti \u0435\u043a\u0441\u043f\u0440\u0435\u0441\u0438\u0432\u043d\u043e\u0441\u0442 \u0435\u043a\u0441\u043f\u0440\u0435\u0441\u0438\u0432\u043d\u043e\u0441\u0442\u0438',
    'variable \u0432\u0430\u0440\u0438\u0430\u0431\u0435\u043b\u044c\u043d\u0430\u044f \u0432\u0430\u0440\u0438\u0430\u0431\u0435\u043b\u044c\u043d\u043e\u0439 promenljiva promenljive varijabilna varijabilne \u043f\u0440\u043e\u043c\u0435\u043d\u0459\u0438\u0432\u0430 \u043f\u0440\u043e\u043c\u0435\u043d\u0459\u0438\u0432\u0435 \u0432\u0430\u0440\u0438\u0458\u0430\u0431\u0438\u043b\u043d\u0430 \u0432\u0430\u0440\u0438\u0458\u0430\u0431\u0438\u043b\u043d\u0435',
)
_SOURCE_TERMS = {term: frozenset(group.split()) for group in _SOURCE_WORDS for term in group.split()}
_SOURCE_STOP = set(('the a an and of in on for to is where find source sources official '
                    '\u0433\u0434\u0435 \u0438\u0441\u043a\u0430\u0442\u044c \u043d\u0430\u0439\u0442\u0438 \u043e\u0444\u0438\u0446\u0438\u0430\u043b\u044c\u043d\u044b\u0439 \u0443\u043a\u0430\u0437\u0430\u043d \u043f\u0435\u0440\u0432\u0438\u0447\u043d\u044b\u0439 \u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a \u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u0438 \u043e\u043f\u0438\u0441\u0430\u043d \u043f\u043e '
                    'gde na\u0107i pronaci prona\u0107i izvor zvani\u010dni zvanicni za u o i '
                    '\u0433\u0434\u0435 \u043d\u0430\u045b\u0438 \u043f\u0440\u043e\u043d\u0430\u045b\u0438 \u0438\u0437\u0432\u043e\u0440 \u0437\u0432\u0430\u043d\u0438\u0447\u043d\u0438 \u0437\u0430 \u0443 \u043e \u0438 \u0432').split())


def _catalog_pointer(record, rules):
    from urllib.parse import urlparse
    parsed = urlparse(record.get('url', ''))
    host = (parsed.hostname or '').rstrip('.')
    declared = set(record.get('source_use_rule_ids', []))
    matched = [rule for rule in rules if rule['id'] in declared or
               ((host == rule['host_suffix'] or host.endswith('.' + rule['host_suffix']))
                and (parsed.path or '/').startswith(rule.get('path_prefix', '/')))]
    unresolved = sorted(declared - {rule['id'] for rule in matched})
    active = record.get('active_use') or 'unknown'
    held = matched or declared or active != 'not_determined'
    pointer = {'qualified_id': record['qualified_id'], 'active_use': active,
               'rights_status': 'restricted' if held else 'unknown',
               'rights_rules': [{k: rule[k] for k in ('id', 'action', 'limits', 'verified_permission_available', 'basis_urls',
                                                    'terms_checked_on', 'terms_locator', 'prohibited_operations')
                                 if k in rule} for rule in matched],
               'unresolved_rule_ids': unresolved, 'permission_inferred': False,
               'citation_scope': 'bibliographic pointer only; no claim support or permission established',
               'metadata_truncated': False}
    for key, size in [('title', 300), ('url', 700), ('region', 120), ('checked_on', 30),
                      ('reading_status', 350), ('limitations', 500)]:
        value = str(record.get(key, 'unknown'))
        pointer[key] = value[:size]
        pointer['metadata_truncated'] |= len(value) > size
    return pointer


def search_sources(root, query, limit=5, domain='all'):
    '''Find local bibliographic pointers independently of the notes index.'''
    if domain not in ('medical', 'psychology', 'all') or not 1 <= limit <= 20:
        raise ValueError('Use domain medical, psychology or all and limit 1-20')
    if not isinstance(query, str) or len(query) > 500 or not 1 <= len(_tokens(query)) <= 24:
        raise ValueError('Use 1-24 tokens and at most 500 characters')
    query = query.strip()
    exact = re.fullmatch(r'(?:medical|psychology):S\d{2,}', query)
    if not exact and re.fullmatch(r'(?:\w+:)?s\d+', query, re.I):
        raise ValueError('Use a qualified source ID such as medical:S12')
    # Ignore a lab preposition only between a test/specimen and a known
    # analyte. Never discard a standalone Na or an unknown qualifier.
    tokens = _tokens(query)
    original = TOKEN.findall(unicodedata.normalize('NFKC', query))
    concepts = concept_index(_metadata(Path(root), 'search-aliases.json', {}))
    terms = set()
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if (0 < i < len(tokens) - 1 and len(original) == len(tokens)
                and (token == '\u043d\u0430' or original[i] == 'na')
                and _SOURCE_TERMS.get(tokens[i - 1], set()) & {'test', 'blood', 'urine'}
                and (tokens[i + 1] in concepts or _SOURCE_TERMS.get(tokens[i + 1], set()) & {
                    'sodium', 'bilirubin', 'immunoglobulins', 'iron', 'ferritin', 'a1c', 'tsh'})):
            i += 1
            continue
        for size in range(min(5, len(tokens) - i), 0, -1):
            phrase = ' '.join(tokens[i:i + size])
            if phrase in concepts:
                terms.add(concepts[phrase])
                break
        else:
            size = 1
            if token not in _SOURCE_STOP:
                terms.add(_SOURCE_TERMS.get(token, frozenset([token])))
        i += size
    # A narrower phrase must win on both sides. For example non-HDL
    # cholesterol cannot provide an HDL cholesterol title match.
    match_labs = any(group in terms for group in concepts.values())
    starts = {word.split()[0] for word in concepts if ' ' in word}

    def field_terms(value):
        words = _tokens(value)
        if not match_labs:
            return set(words)
        found = set()
        pos = 0
        while pos < len(words):
            size = min(5, len(words) - pos) if words[pos] in starts else 1
            while size > 1 and ' '.join(words[pos:pos + size]) not in concepts:
                size -= 1
            chunk = words[pos:pos + size]
            found.add(' '.join(chunk))
            found.update(w for w in chunk if w not in concepts)
            pos += size
        return found

    root = Path(root)
    catalog = _metadata(root, 'source-catalog.json', None)
    if catalog is None:
        raise ValueError('Local source catalog unavailable')
    policy = _metadata(root, 'clinical/source-use-policy.json', None)
    if policy is None:
        policy = _metadata(root, 'source-use-policy.json', None)
    rules = policy['rules'] if policy is not None else []
    ranked = []
    seen = set()
    for record in catalog['records']:
        sid = record['qualified_id']
        if sid in seen:
            raise ValueError('Duplicate qualified source ID')
        seen.add(sid)
        if domain != 'all' and not sid.startswith(domain + ':'):
            continue
        if exact:
            if sid == query:
                ranked.append((0, 0, sid, _catalog_pointer(record, rules)))
            continue
        if not terms:
            continue
        title = field_terms(record.get('title', ''))
        fields = title.union(field_terms(record.get('region', '')))
        coverage = sum(bool(group & title) for group in terms)
        title_region = all(group & fields for group in terms)
        if not title_region and not coverage:
            continue
        pointer = _catalog_pointer(record, rules)
        if not title_region:
            # A title anchor is required. Purpose is an editorial hint, never a claim.
            if not rules or pointer['rights_status'] == 'restricted':
                continue
            fields.update(field_terms(record.get('purpose', '').replace('_', ' ')))
            if not all(group & fields for group in terms):
                continue
        pointer['purpose_match_needed'] = not title_region
        ranked.append((-coverage, len(title), sid, pointer))
    return {'schema': SCHEMA, 'result_type': 'bibliographic_metadata', 'domain': domain,
            'ranking': 'qualified ID or all terms in title, region or title-anchored purpose; prefer title matches then shorter titles',
            'external_content_fetched': False, 'permission_inferred': False,
            'policy_available': bool(rules), 'evidence_status': 'not_appraised_by_search',
            'result_count': len(ranked), 'truncated': len(ranked) > limit,
            'results': [item[-1] for item in sorted(ranked)[:limit]]}


USE_OPERATIONS = ('link', 'quote', 'store_text', 'index_text', 'ai_input', 'redistribute')


def _use_reviews(root):
    from datetime import date
    catalog = _metadata(root, 'source-catalog.json', {})
    sources = _keyed(catalog['records'], 'qualified_id')
    policy = _metadata(root, 'clinical/source-use-policy.json', None)
    if policy is None:
        policy = _metadata(root, 'source-use-policy.json', {})
    if (policy.get('schema') != 'external-clinical-source-use-v1' or
            policy.get('permission_assumed') is not False or not policy.get('rules')):
        raise ValueError('Missing or invalid source-use policy')
    rules = _keyed(policy['rules'], 'id')
    reviews = _keyed(policy['publication_reviews'], 'qualified_id')
    for rule in rules.values():
        denied = rule.get('prohibited_operations', [])
        if not isinstance(denied, list) or not set(denied) <= set(USE_OPERATIONS):
            raise ValueError('Invalid prohibited operation')
        if denied:
            date.fromisoformat(rule['terms_checked_on'])
    for sid, review in reviews.items():
        source = sources.get(sid)
        if not source or any(review[key] != source[key] for key in ('title', 'url', 'checked_on')):
            raise ValueError('Changed publication identity or reading date: ' + sid)
        if date.fromisoformat(review['terms_checked_on']) < date.fromisoformat(review['checked_on']):
            raise ValueError('Review predates catalog check: ' + sid)
        if (not all(isinstance(review[k], str) and review[k].strip()
                    for k in ('version', 'scope', 'terms_locator')) or
                not isinstance(review['basis_urls'], list) or not review['basis_urls'] or
                not all(isinstance(u, str) and u.startswith('https://') for u in review['basis_urls'])):
            raise ValueError('Incomplete rights evidence: ' + sid)
        decisions = _keyed(review['operations'], 'operation')
        if not decisions or not decisions.keys() <= set(USE_OPERATIONS):
            raise ValueError('Invalid operation: ' + sid)
        for decision in decisions.values():
            if (decision['status'] not in ('conditional', 'prohibited', 'review_required') or
                    not isinstance(decision['requirements'], str) or not decision['requirements'].strip()):
                raise ValueError('Invalid decision or missing conditions: ' + sid)
    return sources, rules, reviews


def check_use(root, qualified_id, operation):
    """Offline triage of the named use of external material. Never authorizes an action."""
    if operation not in USE_OPERATIONS:
        raise ValueError('Unknown operation')
    sources, rules, reviews = _use_reviews(Path(root))
    if qualified_id not in sources:
        raise ValueError('Unknown qualified source ID')
    source = sources[qualified_id]
    pointer = _catalog_pointer(source, rules.values())
    review = reviews.get(qualified_id)
    decision = next((d for d in review['operations'] if d['operation'] == operation), None) if review else None
    denials = [r['id'] for r in pointer['rights_rules']
               if operation in rules[r['id']].get('prohibited_operations', [])]
    status = decision['status'] if decision else 'unknown'
    if denials:
        status = 'prohibited'
    elif pointer['rights_status'] == 'restricted' and status != 'prohibited':
        status = 'policy_hold'
    return {'schema': 'publication-use-v1', 'qualified_id': qualified_id, 'url': source['url'],
            'operation': operation, 'status': status, 'prohibiting_rules': denials,
            'matched_rules': pointer['rights_rules'], 'unresolved_rule_ids': pointer['unresolved_rule_ids'],
            'review': {k: v for k, v in review.items() if k != 'operations'} if review else None,
            'requirements': decision['requirements'] if decision and status == decision['status'] else None,
            'next_step': 'verify_scope_and_conditions' if status == 'conditional' else
                         'stop' if status in ('prohibited', 'policy_hold') else 'check_terms_first',
            'permission_inferred': False, 'external_content_fetched': False}


def lookup_source(root, qualified_id):
    if not re.fullmatch(r'(?:medical|psychology):S\d{2,}', qualified_id):
        raise ValueError('Use an explicit medical:Sxx or psychology:Sxx source ID')
    snapshot = _snapshot(root)
    if not any(r['qualified_id'] == qualified_id for r in snapshot[2].get('records', [])):
        raise ValueError('Unknown source ID')
    source = _provenance({'text': qualified_id, 'canonical_path': 'knowledge/00_KNOWLEDGE_POLICY.md'}, snapshot)[0]
    return {'schema': SCHEMA, 'result_type': 'bibliographic_metadata', 'source': source,
            'external_content_fetched': False, 'evidence_status': 'not_appraised_by_search',
            'permission_inferred': False, 'fingerprint': snapshot[-1]}


def status(root, index_path=None):
    snapshot = _snapshot(root)
    conn = _connect(snapshot, index_path)
    try:
        return {'schema': SCHEMA, 'fingerprint': snapshot[-1], 'notes': len(snapshot[1]),
                'sections': conn.execute('SELECT count(*) FROM sections').fetchone()[0],
                'searchable_units': conn.execute('SELECT count(*) FROM search').fetchone()[0],
                'source_records': len(snapshot[2].get('records', [])), 'permission_inferred': False}
    finally:
        conn.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=None)
    parser.add_argument('--index', type=Path)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('build')
    sub.add_parser('status')
    find = sub.add_parser('search')
    find.add_argument('query')
    find.add_argument('--limit', type=int, default=5)
    find.add_argument('--alternate-query', action='append', default=[])
    get = sub.add_parser('fetch')
    get.add_argument('section_id')
    get.add_argument('--offset', type=int, default=0)
    get.add_argument('--max-chars', type=int, default=12000)
    get.add_argument('--expected-sha256')
    sources = sub.add_parser('sources', help='Search local bibliographic titles and regions')
    sources.add_argument('query')
    sources.add_argument('--limit', type=int, default=5)
    sources.add_argument('--domain', choices=('medical', 'psychology', 'all'), default='all')
    trace = sub.add_parser('claims', help='Inspect authored clinical and statistical links by topic or exact claim ID')
    selector = trace.add_mutually_exclusive_group(required=True)
    selector.add_argument('--topic')
    selector.add_argument('--id', dest='claim_id')
    rights = sub.add_parser('rights', help='Check one proposed use of an external publication')
    rights.add_argument('qualified_id')
    rights.add_argument('operation', choices=USE_OPERATIONS)
    source = sub.add_parser('source')
    source.add_argument('qualified_id')
    source.add_argument('--claims', action='store_true', help='Include available clinical and statistical claim links')
    for command in (trace, source):
        command.add_argument('--include-numbered', action='store_true',
                             help='Also query numbered medical notes in a source checkout')
    args = parser.parse_args(argv)
    root = args.root or discover_root()
    try:
        if args.command == 'search':
            result = search(root, args.query, args.limit, args.index, args.alternate_query)
        elif args.command == 'fetch':
            result = fetch(root, args.section_id, args.offset, args.max_chars, args.index, args.expected_sha256)
        elif args.command == 'sources':
            result = search_sources(root, args.query, args.limit, args.domain)
        elif args.command == 'claims':
            result = claim_links(root, topic=args.topic, claim_id=args.claim_id, include_numbered=args.include_numbered)
        elif args.command == 'rights':
            result = check_use(root, args.qualified_id, args.operation)
        elif args.command == 'source':
            result = lookup_source(root, args.qualified_id)
            if args.claims or args.include_numbered:
                result['claims'] = claim_links(root, args.qualified_id, include_numbered=args.include_numbered)
        else:
            result = (build_index if args.command == 'build' else status)(root, args.index)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError) as error:
        print(json.dumps({'error': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
