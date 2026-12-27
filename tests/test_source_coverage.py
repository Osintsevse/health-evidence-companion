"""Entirely synthetic intake, readback and ledger projections."""
from dataclasses import replace
from hashlib import sha256
import importlib.util
from pathlib import Path
import unittest


script = Path(__file__).resolve().parents[1] / 'skills/health-record-import/scripts/source_coverage.py'
spec = importlib.util.spec_from_file_location('source_coverage', script)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

BINDING = dict(record_id='SYN-OWNER', snapshot_id='SYN-SNAPSHOT')
RECEIVED = sha256(b'synthetic attachment').hexdigest()
OTHER = sha256(b'other synthetic bytes').hexdigest()
LOCATION = dict(**BINDING, state='committed', ledger_readback_status='rows_verified',
                record_status='active', source_id='S1', source_document_id='D1', source_locator='P1')
ITEM = audit.Occurrence(**BINDING, occurrence_id='I1', ownership='confirmed', file_id='F1',
                        verified_sha256=RECEIVED, unresolved_fields=('A',))
FILE = audit.Original(**BINDING, file_id='F1', verified_sha256=RECEIVED)
PAGE = audit.Source(**LOCATION, received_sha256=RECEIVED, storage_readback_status='bytes_verified',
                    file_id='F1')
LINK = audit.Link(**LOCATION, entry_id='E1', review_status='verified_from_source',
                  source_kind='medical_document', source_sha256=RECEIVED)


def check(**changes):
    batch = dict(occurrences=[ITEM], originals=[FILE], documents=[PAGE],
                 links=[LINK], listings_complete=True)
    batch.update(changes)
    return audit.audit_source_coverage(**BINDING, **batch)


class SourceCoverageTests(unittest.TestCase):
    def test_aliases_and_identical_copies_do_not_merge_or_register_by_hash(self):
        repeat = replace(ITEM, occurrence_id='I2', unresolved_fields=None)
        copy = replace(FILE, file_id='F2')
        files = [FILE, copy, replace(FILE, file_id='F3', verified_sha256=OTHER)]
        result = check(occurrences=[ITEM, repeat], originals=files)
        counts = result['observed_counts']
        self.assertEqual((counts['occurrences'], counts['stored_originals'],
                          counts['distinct_verified_contents']), (2, 3, 2))
        self.assertEqual(result['aliases'], {'F1': ('I1', 'I2')})
        self.assertEqual(result['equal_bytes'], [('F1', 'F2')])
        self.assertEqual(result['gaps']['unregistered_originals'], ['F2', 'F3'])
        self.assertEqual(result['occurrences']['I1']['unresolved_fields'], ('A',))
        self.assertEqual((counts['known_unresolved_fields'], counts['unknown_field_lists']), (1, 1))
        self.assertEqual(result['sources']['S1']['verified_entries'], ('E1',))
        self.assertNotIn(RECEIVED, repr(result))
        self.assertEqual(files, [FILE, copy, replace(FILE, file_id='F3', verified_sha256=OTHER)])

    def test_pages_documents_and_separate_photographs_need_exact_links(self):
        second = replace(PAGE, source_id='S2', source_locator='P2')
        another = replace(PAGE, source_id='S3', source_document_id='D2')
        photo = replace(PAGE, source_id='S4', file_id='F2', received_sha256=OTHER)
        item = replace(ITEM, occurrence_id='I2', file_id='F2', verified_sha256=OTHER)
        file = replace(FILE, file_id='F2', verified_sha256=OTHER)
        links = [LINK, replace(LINK, source_id='S2'), replace(LINK, source_id='S3'),
                 replace(LINK, source_id='S4')]
        batch = dict(occurrences=[ITEM, item], originals=[FILE, file],
                     documents=[PAGE, second, another, photo], links=links)
        self.assertEqual(check(**batch)['gaps']['sources_without_verified_links'], ['S2', 'S3', 'S4'])
        links[1] = replace(links[1], source_locator='P2')
        self.assertEqual(check(**batch)['observed_counts']['sources_with_verified_links'], 2)

    def test_missing_id_counted_once_and_unmapped_repeat_stays_pending(self):
        items = [ITEM, replace(ITEM, occurrence_id='I2'), replace(ITEM, occurrence_id='I3', file_id=None)]
        result = check(occurrences=items, originals=[replace(FILE, file_id='F2')])
        self.assertEqual(result['gaps']['missing_originals'], ['F1'])
        self.assertEqual(result['observed_counts']['pending_occurrences'], 1)
        self.assertEqual(result['occurrences']['I1']['storage'], 'missing')
        self.assertEqual(result['occurrences']['I3']['storage'], 'pending')

    def test_incomplete_inventory_defaults_to_unknown_even_when_empty(self):
        result = audit.audit_source_coverage(**BINDING, occurrences=[ITEM], originals=[],
                                             documents=[PAGE], links=[])
        self.assertEqual(result['occurrences']['I1']['storage'], 'unknown')
        self.assertIsNone(result['sources']['S1']['verified_entries'])
        for name, ids in result['gaps'].items():
            self.assertIsNone(ids)
            self.assertIsNone(result['observed_counts'][name])
        for invalid in (1, 'True', None):
            with self.assertRaises(ValueError):
                check(listings_complete=invalid)

    def test_empty_and_unavailable_listings_are_distinct(self):
        empty = dict(occurrences=[], originals=[], documents=[], links=[])
        known = check(**empty)
        unknown = check(**empty, listings_complete=False)
        for name in known['gaps']:
            self.assertEqual(known['observed_counts'][name], 0)
            self.assertIsNone(unknown['observed_counts'][name])
        partial = check(listings_complete=False)
        self.assertEqual(partial['observed_counts']['matched_occurrences'], 1)
        self.assertEqual(partial['sources']['S1']['verified_entries'], ('E1',))

    def test_unverified_and_mismatched_bytes_are_not_linked(self):
        for digest, expected in [(OTHER, 'mismatch'), (None, 'pending')]:
            result = check(originals=[replace(FILE, verified_sha256=digest)])
            self.assertEqual(result['occurrences']['I1']['storage'], expected)
            self.assertEqual(result['observed_counts']['originals_without_readback'], int(digest is None))
            self.assertEqual(result['observed_counts']['sources_with_verified_links'], 0)
        for changes in (dict(occurrences=[replace(ITEM, verified_sha256=None)]),
                        dict(documents=[replace(PAGE, received_sha256=OTHER)]),
                        dict(documents=[replace(PAGE, storage_readback_status='metadata_verified')]),
                        dict(links=[replace(LINK, source_sha256=OTHER)])):
            self.assertEqual(check(**changes)['gaps']['sources_without_verified_links'], ['S1'])

    def test_ambiguous_or_mixed_alias_blocks_link_without_hiding_the_file(self):
        for status in ('ambiguous', 'mixed'):
            item = replace(ITEM, occurrence_id='I2', ownership=status)
            result = check(occurrences=[ITEM, item])
            self.assertEqual(result['occurrences']['I2']['ownership'], status)
            self.assertEqual(result['observed_counts']['stored_originals'], 1)
            self.assertEqual(result['observed_counts']['sources_with_verified_links'], 0)

    def test_pending_inactive_or_unverified_rows_are_insufficient(self):
        for change in (dict(state='staged'), dict(record_status='superseded'),
                       dict(ledger_readback_status='pending')):
            result = check(documents=[replace(PAGE, **change)])
            self.assertEqual(result['gaps']['unregistered_originals'], ['F1'])
            self.assertEqual(result['gaps']['sources_without_verified_links'], ['S1'])
            self.assertEqual(check(links=[replace(LINK, **change)])['gaps']['sources_without_verified_links'], ['S1'])
        for change in (dict(review_status='needs_review'), dict(review_status='user_confirmed'),
                       dict(source_kind='owner_report'), dict(source_locator=None)):
            result = check(links=[replace(LINK, **change)])
            self.assertEqual(result['observed_counts']['sources_with_verified_links'], 0)
        result = check(documents=[replace(PAGE, source_locator=None)],
                       links=[replace(LINK, source_locator=None)])
        self.assertEqual(result['observed_counts']['sources_without_verified_links'], 1)

    def test_refuse_cross_snapshot_owner_and_duplicate_rows(self):
        for name, row in [('occurrences', ITEM), ('originals', FILE), ('documents', PAGE), ('links', LINK)]:
            for rows in ([row, row], [replace(row, record_id='SYN-OTHER')],
                         [replace(row, snapshot_id='STALE')]):
                with self.assertRaises(ValueError):
                    check(**{name: rows})
        with self.assertRaises(ValueError):
            check(documents=[PAGE, replace(PAGE, source_id='S2')])

    def test_refuse_bad_digests_paths_and_free_text_without_echoing_input(self):
        for change in (dict(occurrences=[replace(ITEM, verified_sha256='0123')]),
                       dict(occurrences=[replace(ITEM, ownership=True)]),
                       dict(occurrences=[replace(ITEM, occurrence_id=('I1',))]),
                       dict(occurrences=[replace(ITEM, unresolved_fields=('synthetic free text',))]),
                       dict(originals=[replace(FILE, file_id='../synthetic')]),
                       dict(documents=[replace(PAGE, source_locator='synthetic free text')]),
                       dict(links=[replace(LINK, source_sha256='x' * 64)])):
            with self.assertRaises(ValueError) as caught:
                check(**change)
            self.assertNotIn('synthetic', str(caught.exception))
