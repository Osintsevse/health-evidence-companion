"""Read-only audit and create-only repair of missing private document views."""
import hashlib
import os
from pathlib import Path
import re
import stat
from urllib.parse import quote

import file_ledger as ledger


LABELS = {
    'document': 'Document', 'date': 'Document date', 'original': 'Verified local original',
    'unavailable': 'No verified local link supplied.',
    'empty': 'No effective fact rows linked to this document. Consult the original.',
    'clinical_entries': 'Clinical entries', 'medication_orders': 'Orders',
    'medication_use_events': 'Medicine use events', 'observations': 'Observations',
    'locator': 'Source', 'review': 'Review', 'uncertainty': 'Uncertainty',
    'followup': 'Follow-up',
}
_RESERVED = re.compile(r'(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)', re.I)
_ESCAPE = {ord(c): f'&#{ord(c)};' for c in '&<>[]!*_`~|\\:'}
_RAW_FIELDS = {
    'observations': ('analyte_name_raw', 'raw_value', 'unit_raw', 'reference_range_raw'),
    'medication_orders': ('brand_raw', 'inn_raw', 'strength_raw', 'dose_raw', 'regimen_raw', 'duration_raw'),
    'medication_use_events': ('product_identity_raw', 'event_type', 'dose_taken_raw', 'regimen_reported_raw',
                              'benefit_reported_raw', 'adverse_effect_reported_raw'),
    'clinical_entries': ('statement_raw',),
}


def _check_path(path):
    """Reject symbolic links and Windows junctions, including dangling ones."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError('Redirected archive path')
    return True


def _details(reader):
    folder = Path(reader)
    if not _check_path(folder) or not folder.is_dir():
        raise ValueError('Missing reader folder')
    details = folder / 'details'
    if _check_path(details) and not details.is_dir():
        raise ValueError('Expected a details directory')
    return details


def audit_details(tables, reader):
    """Return missing active IDs only. Presence does not verify the page content."""
    directory = _details(reader)
    missing = []
    seen = set()
    for key in ledger.active(tables, 'documents'):
        if not ledger.valid_id(key) or key.casefold() in seen or _RESERVED.match(key):
            raise ValueError('Unsafe or colliding document ID')
        seen.add(key.casefold())
        page = directory / (key + '.md')
        if not _check_path(page):
            missing.append(key)
        elif not page.is_file() or not page.stat().st_size:
            raise ValueError('Invalid existing detail page. Preserve and review it.')
    return sorted(missing)


def _inside(root, relative):
    if (not isinstance(relative, str) or ':' in relative or '\\' in relative or
            any(not p or p.endswith((' ', '.')) or _RESERVED.match(p) for p in relative.split('/'))):
        raise ValueError('Expected an archive-relative path')
    path = root
    for part in relative.split('/'):
        path /= part
        if not _check_path(path):
            raise ValueError('Missing archive path')
    if root not in path.resolve(strict=True).parents:
        raise ValueError('Path outside archive')
    return path


def _original(root, directory, name, doc):
    path = _inside(root, name)
    if not path.is_file():
        raise ValueError('Invalid original file')
    with path.open('rb') as source:
        if hashlib.file_digest(source, 'sha256').hexdigest() != doc.get('received_sha256'):
            raise ValueError('Original checksum mismatch')
    return quote(Path(os.path.relpath(path, directory)).as_posix())


def _plain(value):
    # One line of literal text, including untrusted source quotes and labels.
    return ' '.join(str(value).splitlines()).translate(_ESCAPE)


def _render(doc, groups, link, labels):
    lines = ['# ' + labels['document'] + ' · ' + _plain(doc['entry_id'])]
    if doc.get('document_date'):
        lines.append(labels['date'] + ' · ' + _plain(doc['document_date']))
    lines.append(f"[{labels['original']}]({link})" if link else labels['unavailable'])
    if not groups:
        lines.append(labels['empty'])
    for table, rows in groups.items():
        lines.append('## ' + labels[table])
        for row in rows:
            lines.append('### ' + _plain(row['entry_id']))
            fields = [('review', 'review_status'), ('locator', 'source_locator')]
            if row.get('event_date'):
                lines.append('> ' + _plain(row['event_date']))
            for label, key in fields:
                lines.append(labels[label] + ' · ' + _plain(row.get(key) or '—'))
            # No inference from orders to use. Keep unresolved raw readings visible.
            raw = ' · '.join(_plain(row[k]) for k in _RAW_FIELDS[table] if row.get(k))
            if raw:
                lines.append('> ' + raw)
            if row.get('source_text') and _plain(row['source_text']) != raw:
                lines.append('> ' + _plain(row['source_text']))
            for label, key in [('followup', 'followup_raw'), ('uncertainty', 'uncertainties')]:
                if row.get(key):
                    lines.append(labels[label] + ' · ' + _plain(row[key]))
    return ('\n\n'.join(lines) + '\n').encode('utf-8')


def repair_details(tables, reader, *, archive_root, originals=None, labels=None):
    """The caller verifies scope, current ledger and single writer before repair.

    originals maps document IDs to private root-relative POSIX paths. Validate
    every requested missing page before creating any. Retry after a new audit.
    """
    root = Path(archive_root).absolute()
    if not _check_path(root) or not root.is_dir():
        raise ValueError('Missing archive root')
    relative = Path(reader).absolute().relative_to(root)
    root = root.resolve(strict=True)
    reader = _inside(root, relative.as_posix())
    missing = audit_details(tables, reader)
    docs = ledger.active(tables, 'documents')
    originals = {} if originals is None else originals
    if not isinstance(originals, dict) or originals.keys() - docs.keys():
        raise ValueError('Unexpected original mapping')
    if not missing:
        return []
    directory = _details(reader)
    words = {key: _plain(value) for key, value in (LABELS | (labels or {})).items()}
    groups = {key: {} for key in missing}
    for table in ledger.FACTS:
        for row in ledger.effective(tables, table).values():
            key = row.get('source_document_id')
            if key in groups:
                groups[key].setdefault(table, []).append(row)
    pages = {}
    for key in missing:
        link = _original(root, directory, originals[key], docs[key]) if key in originals else None
        pages[key] = _render(docs[key], groups[key], link, words)
    directory.mkdir(mode=0o700, exist_ok=True)
    for key, raw in pages.items():
        page = _details(reader) / (key + '.md')
        ledger.fresh(page, raw)  # exclusive create, fsync and byte readback
    return missing
