"""Read-only audit of one authorized private batch, using opaque host projections.

Use stable tokens for IDs, locators and unresolved fields. The host must validate
scope, read original bytes, resolve corrections and join each row to its import.
Pass None for unavailable digests. Never derive occurrence IDs from file hashes.
These inputs are temporary, not archive rows. A link covers only its exact
source unit. No count proves complete intake, transcription or clinical review.
"""
from collections import defaultdict
from dataclasses import dataclass
import re


@dataclass(frozen=True, kw_only=True)
class _Bound:
    record_id: str
    snapshot_id: str


@dataclass(frozen=True, kw_only=True)
class Occurrence(_Bound):
    """One supplied attachment, including each repeat. Use None when unresolved fields are unknown."""
    occurrence_id: str
    ownership: str
    file_id: str | None
    verified_sha256: str | None
    unresolved_fields: tuple[str, ...] | None


@dataclass(frozen=True, kw_only=True)
class Original(_Bound):
    """One observed storage ID and the digest from independent byte readback."""
    file_id: str
    verified_sha256: str | None


@dataclass(frozen=True, kw_only=True)
class _LedgerRow(_Bound):
    state: str
    ledger_readback_status: str
    record_status: str
    source_id: str
    source_document_id: str
    source_locator: str | None

    def accepted(self):
        return (self.state == 'committed' and self.ledger_readback_status == 'rows_verified'
                and self.record_status == 'active')


@dataclass(frozen=True, kw_only=True)
class Source(_LedgerRow):
    """One document location in one file, including locations yielding no facts."""
    file_id: str
    received_sha256: str | None
    storage_readback_status: str


@dataclass(frozen=True, kw_only=True)
class Link(_LedgerRow):
    """One proposed evidence link. Bind the reviewed bytes independently."""
    entry_id: str
    source_kind: str
    review_status: str
    source_sha256: str | None


def _tokens(*values):
    if not all(isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,128}', v) for v in values):
        raise ValueError('Use opaque tokens only')


def _digest(value):
    if value is not None and not (isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value)):
        raise ValueError('Expected a SHA-256 digest or None')


def audit_source_coverage(record_id, snapshot_id, *, occurrences, originals, documents,
                          links, listings_complete=False):
    """Return private observations. Only assert absence after all four complete listings.

    Count one pending occurrence per unmapped or unverified attachment. Missing
    originals count distinct referenced file IDs. Registration requires an active
    verified import, even if byte integrity or transcription remains unresolved.
    """
    _tokens(record_id, snapshot_id)
    if type(listings_complete) is not bool:
        raise ValueError('Listing status must be boolean')

    def index(rows, kind, key):
        result = {}
        for row in rows:
            if type(row) is not kind or (row.record_id, row.snapshot_id) != (record_id, snapshot_id):
                raise ValueError('Wrong projection, record or snapshot')
            if isinstance(row, _LedgerRow):
                _tokens(row.source_document_id)
                if row.source_locator is not None:
                    _tokens(row.source_locator)
            identity = key(row)
            _tokens(*(identity if kind is Link else (identity,)))
            if identity in result:
                raise ValueError('Duplicate projection ID')
            result[identity] = row
        return result

    files = index(originals, Original, lambda r: r.file_id)
    intake = index(occurrences, Occurrence, lambda r: r.occurrence_id)
    sources = index(documents, Source, lambda r: r.source_id)
    evidence = index(links, Link, lambda r: (r.source_id, r.entry_id))

    contents = defaultdict(list)
    for file_id, original in files.items():
        _digest(original.verified_sha256)
        if original.verified_sha256:
            contents[original.verified_sha256].append(file_id)

    mapped = {}
    aliases = defaultdict(list)
    confirmed, disputed = set(), set()
    for key, item in intake.items():
        if item.ownership not in ('confirmed', 'ambiguous', 'mixed'):
            raise ValueError('Unknown ownership status')
        fields = item.unresolved_fields
        if fields is not None:
            if not isinstance(fields, tuple):
                raise ValueError('Expected field tokens or None')
            _tokens(*fields)
            if len(set(fields)) != len(fields):
                raise ValueError('Duplicate unresolved field')
        _digest(item.verified_sha256)
        file_id = item.file_id
        if file_id is not None:
            _tokens(file_id)
            aliases[file_id].append(key)
        if file_id is None:
            status = 'pending'
        elif file_id not in files:
            status = 'missing' if listings_complete else 'unknown'
        elif not item.verified_sha256 or not files[file_id].verified_sha256:
            status = 'pending'
        elif item.verified_sha256 != files[file_id].verified_sha256:
            status = 'mismatch'
        else:
            status = 'matched'
        if item.ownership != 'confirmed' or status == 'mismatch':
            disputed.add(file_id)
        elif status == 'matched':
            confirmed.add(file_id)
        mapped[key] = dict(file_id=file_id, storage=status, ownership=item.ownership,
                           unresolved_fields=fields)

    locations, registered, usable = set(), set(), set()
    for key, source in sources.items():
        _tokens(source.file_id)
        _digest(source.received_sha256)
        location = source.file_id, source.source_document_id, source.source_locator
        if location in locations:
            raise ValueError('Repeated source location')
        locations.add(location)
        if source.accepted():
            registered.add(source.file_id)
            if (source.file_id in confirmed and source.file_id not in disputed
                    and source.storage_readback_status == 'bytes_verified'
                    and files[source.file_id].verified_sha256 == source.received_sha256
                    and source.source_locator is not None):
                usable.add(key)

    linked = defaultdict(list)
    for (key, entry_id), link in evidence.items():
        _digest(link.source_sha256)
        if key not in usable:
            continue
        source = sources[key]
        if (link.accepted() and link.review_status == 'verified_from_source'
                and link.source_kind == 'medical_document'
                and link.source_document_id == source.source_document_id
                and link.source_locator == source.source_locator
                and link.source_sha256 == source.received_sha256):
            linked[key].append(entry_id)

    expected = set(aliases) | {s.file_id for s in sources.values()}
    gaps = dict(missing_originals=expected - files.keys(),
                unregistered_originals=files.keys() - registered,
                sources_without_verified_links=sources.keys() - linked.keys())
    counts = dict(occurrences=len(intake), stored_originals=len(files), sources=len(sources),
                  distinct_verified_contents=len(contents),
                  originals_without_readback=sum(f.verified_sha256 is None for f in files.values()),
                  ambiguous_occurrences=sum(r.ownership == 'ambiguous' for r in intake.values()),
                  mixed_occurrences=sum(r.ownership == 'mixed' for r in intake.values()),
                  known_unresolved_fields=sum(len(r.unresolved_fields or ()) for r in intake.values()),
                  unknown_field_lists=sum(r.unresolved_fields is None for r in intake.values()),
                  matched_occurrences=sum(m['storage'] == 'matched' for m in mapped.values()),
                  pending_occurrences=sum(m['storage'] == 'pending' for m in mapped.values()),
                  mismatches=sum(m['storage'] == 'mismatch' for m in mapped.values()),
                  sources_with_verified_links=len(linked))
    counts.update({k: len(v) if listings_complete else None for k, v in gaps.items()})
    return dict(record_id=record_id, snapshot_id=snapshot_id, listings_complete=listings_complete,
                observed_counts=counts, occurrences=mapped,
                aliases={k: tuple(v) for k, v in aliases.items() if len(v) > 1},
                equal_bytes=[tuple(v) for v in contents.values() if len(v) > 1],
                sources={k: dict(file_id=s.file_id, source_document_id=s.source_document_id,
                                 source_locator=s.source_locator,
                                 verified_entries=(tuple(linked.get(k, ()))
                                                   if listings_complete or k in linked else None))
                         for k, s in sources.items()},
                gaps={k: sorted(v) if listings_complete else None for k, v in gaps.items()})
