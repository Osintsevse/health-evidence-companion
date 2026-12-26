"""Local candidate lookup over one authorized file_ledger.load() snapshot."""
from collections import defaultdict
import importlib.util
from pathlib import Path
import re
import unicodedata


_spec = importlib.util.spec_from_file_location('file_ledger', Path(__file__).with_name('file_ledger.py'))
_ledger = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ledger)

# Keep administrative timestamps, storage identifiers, paths and auxiliary tables
# out of clinical search. A document date and an event date have distinct roles.
_FIELDS = {
    'documents': ('document_kind', 'document_date'),
    'observations': ('analyte_name_raw', 'method_raw', 'laboratory_raw', 'issued_date'),
    'clinical_entries': ('entry_kind', 'clinician_raw', 'organization_raw', 'specialty_raw',
                         'statement_raw', 'followup_raw', 'completion_status_raw', 'code'),
    'medication_orders': ('brand_raw', 'inn_raw', 'prescriber_raw', 'indication_raw',
                          'form_raw', 'regimen_raw', 'duration_raw'),
    'medication_use_events': ('product_identity_raw', 'event_type', 'regimen_reported_raw',
                              'benefit_reported_raw', 'adverse_effect_reported_raw'),
}
_TOKEN = re.compile(r'(?<!\d)(?:\d{4}-\d{2}(?:-\d{2})?|\d{2}\.\d{2}\.\d{4})(?!\d)|[^\W_]+')


def _words(text):
    if not isinstance(text, str):
        raise ValueError('Expected text')
    text = unicodedata.normalize('NFC', text.casefold()).replace('đ', 'dj')
    # Strip accents on Latin letters only. Preserve distinct non-Latin letters.
    text = ''.join(unicodedata.normalize('NFD', c)[0]
                   if unicodedata.name(c, '').startswith('LATIN') else c for c in text)
    return tuple('-'.join(reversed(w.split('.'))) if '.' in w else w
                 for w in _TOKEN.findall(text))


def _clauses(query, aliases):
    words = _words(query)
    if not words or not isinstance(aliases, dict):
        raise ValueError('Expected search terms and an alias mapping')
    groups = {}
    for label, names in aliases.items():
        if not isinstance(names, list):
            raise ValueError('Expected alias lists')
        phrases = frozenset(_words(name) for name in (label, *names))
        for phrase in phrases:
            if not phrase or groups.setdefault(phrase, phrases) != phrases:
                raise ValueError('Empty or ambiguous alias')
    # A configured multi-word name must match as a whole within one field.
    sizes = sorted({len(p) for p in groups}, reverse=True)
    result = {}
    pos = 0
    while pos < len(words):
        phrase = next((words[pos:pos+n] for n in sizes if words[pos:pos+n] in groups),
                      words[pos:pos+1])
        result[phrase] = groups.get(phrase, {phrase})
        pos += len(phrase)
    return result


def _contains(words, phrase):
    if len(phrase) == 1:
        term = phrase[0]
        if re.fullmatch(r'\d{4}(?:-\d{2})?', term):
            return any(w == term or w.startswith(term + '-') for w in words)
        return term in words
    return any(words[i:i+len(phrase)] == phrase for i in range(len(words) - len(phrase) + 1))


def search(tables, query, aliases=None, document_tags=None):
    """Return pointers, never excerpts, for exact words and explicit local aliases.

    All clauses must match within a row or one active source document. Only
    contributing rows appear. A document match establishes co-occurrence only.
    Keep review_status and date roles when reading the source to assess a hit.
    """
    clauses = _clauses(query, {} if aliases is None else aliases)
    documents = _ledger.active(tables, 'documents')
    tags = {} if document_tags is None else document_tags
    if not isinstance(tags, dict) or tags.keys() - documents.keys() or any(
            not isinstance(v, list) or not all(isinstance(t, str) and t.strip() for t in v)
            for v in tags.values()):
        raise ValueError('Check local tags against the active document IDs')
    groups = defaultdict(list)
    for table, fields in _FIELDS.items():
        if table == 'documents':
            rows = documents
        else:
            rows = _ledger.effective(tables, table)
            fields = (*fields, 'event_date', 'source_text')
        for key, row in rows.items():
            matched, via_alias, covered = [], [], set()
            values = [(field, row.get(field)) for field in fields]
            if table == 'documents':
                values.extend(('private_tag', tag) for tag in tags.get(key, ()))
            for field, value in values:
                if not value:
                    continue
                words = _words(value)
                for term, choices in clauses.items():
                    if _contains(words, term):
                        covered.add(term)
                    elif any(_contains(words, p) for p in choices if p != term):
                        covered.add(term)
                        via_alias.append(field)
                    else:
                        continue
                    matched.append(field)
            if not covered:
                continue
            doc = key if table == 'documents' else row.get('source_document_id')
            group = ('documents', doc) if doc in documents else (table, key)
            hit = dict(table=table, entry_id=key, source_document_id=doc,
                       matched_fields=sorted(set(matched)), alias_fields=sorted(set(via_alias)),
                       match_scope='row' if len(covered) == len(clauses) else 'document',
                       event_date=row.get('event_date'), document_date=documents.get(doc, {}).get('document_date'),
                       review_status=row.get('review_status'))
            groups[group].append((covered, hit))
    results = []
    for matches in groups.values():
        if set().union(*(terms for terms, _ in matches)) == clauses.keys():
            results.extend(hit for _, hit in matches)
    return sorted(results, key=lambda hit: hit['event_date'] or hit['document_date'] or '', reverse=True)
