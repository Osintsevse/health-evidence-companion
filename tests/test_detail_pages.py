"""Synthetic private reader files only."""
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


scripts = Path(__file__).resolve().parents[1] / 'skills/health-record-import/scripts'
with patch.object(sys, 'path', [str(scripts), *sys.path]):
    import detail_pages as pages
    import file_ledger as ledger


def item(key, **extra):
    return dict(entry_id=key, import_id='batch', record_status='active', **extra)


class DetailPagesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.reader = self.root / 'reader'
        self.reader.mkdir()
        self.details = self.reader / 'details'
        self.original = self.root / 'sample (#).txt'
        self.original.write_bytes(b'synthetic')
        self.tables = {name: [] for name in ledger.TABLES}
        self.tables['imports'] = [dict(import_id='batch', state='committed', ledger_readback_status='rows_verified')]
        self.tables['documents'] = [item('D1', received_sha256=ledger.digest(b'synthetic'),
                                         original_filename='../never-use-as-a-link', document_date='2040-02'),
                                    item('D2')]

    def repair(self, **kwargs):
        return pages.repair_details(self.tables, self.reader, archive_root=self.root, **kwargs)

    def test_audit_then_repair_and_preserve_custom_reader(self):
        self.assertEqual(pages.audit_details(self.tables, self.reader), ['D1', 'D2'])
        self.assertFalse(self.details.exists())
        self.details.mkdir()
        existing = self.details / 'D2.md'
        existing.write_bytes(b'preserved')
        self.assertEqual(self.repair(originals={'D1': self.original.name}), ['D1'])
        self.assertEqual(existing.read_bytes(), b'preserved')
        page = (self.details / 'D1.md').read_text(encoding='utf8')
        self.assertIn('(../../sample%20%28%23%29.txt)', page)
        self.assertIn('2040-02', page)
        self.assertNotIn('2040-02-01', page)
        self.assertNotIn('never-use', page)
        self.assertIn(pages.LABELS['empty'], page)
        self.assertEqual(self.repair(), [])
        self.assertEqual(pages.audit_details(self.tables, self.reader), [])

    def test_effective_rows_and_literal_text(self):
        self.tables['clinical_entries'] = [
            item('C1', source_document_id='D1', statement_raw='withdrawn'),
            item('C2', source_document_id='D1', source_locator='sample line 2',
                 statement_raw='<script>\n![x](data:text/html,abc)', followup_raw='optional review',
                 uncertainties='pending', review_status='unreadable')]
        self.tables['corrections'] = [item('R', target_table='clinical_entries', target_entry_id='C1',
                                           replacement_entry_id=None, review_status='user_confirmed')]
        self.tables['observations'] = [item('O1', source_document_id='D1', raw_value='0.000')]
        self.tables['medication_orders'] = [item('P1', source_document_id='D1', brand_raw='Demo Order')]
        self.tables['medication_use_events'] = [item('U1', source_document_id='D2', source_text='Demo Event')]
        self.assertEqual(self.repair(), ['D1', 'D2'])
        page = (self.details / 'D1.md').read_text(encoding='utf8')
        for text in ('sample line 2', 'optional review', 'pending', 'unreadable', '0.000', 'Demo Order'):
            self.assertIn(text, page)
        for text in ('withdrawn', '<script>', '![', '](', 'Demo Event'):
            self.assertNotIn(text, page)
        self.assertIn('Demo Event', (self.details / 'D2.md').read_text(encoding='utf8'))

    def test_staged_rows_are_excluded(self):
        self.tables['imports'][0]['ledger_readback_status'] = 'pending'
        self.assertEqual(self.repair(), [])
        self.assertFalse(self.details.exists())

    def test_bad_document_id_and_collisions(self):
        for key in ('../evil', 'x:y', 'AUX', 'd1', 'a/b', r'a\b'):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.tables['documents'][1]['entry_id'] = key
                self.repair()
        self.assertFalse(self.details.exists())

    def test_every_link_checked_before_creation(self):
        self.tables['documents'][1]['received_sha256'] = ledger.digest(b'synthetic')
        for name in ('reader/../' + self.original.name, self.original.as_posix(), 'https://invalid.test'):
            with self.subTest(path=name), self.assertRaises(ValueError):
                self.repair(originals={'D1': self.original.name, 'D2': name})
        self.tables['documents'][1]['received_sha256'] = ledger.digest(b'changed')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            self.repair(originals={'D1': self.original.name, 'D2': self.original.name})
        self.assertFalse(self.details.exists())
        other = self.root / 'elsewhere'
        other.mkdir()
        with self.assertRaises(ValueError):
            pages.repair_details(self.tables, self.reader, archive_root=other)

    def test_redirected_directory_is_never_used(self):
        # Exercise both POSIX links and Windows junctions without elevated privileges.
        original_lstat = Path.lstat
        for redirected in (SimpleNamespace(st_mode=stat.S_IFLNK),
                           SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)):
            def lstat(path):
                return redirected if path == self.details else original_lstat(path)

            with patch.object(Path, 'lstat', lstat), self.assertRaisesRegex(ValueError, 'Redirected'):
                self.repair()
        self.assertFalse(self.details.exists())

    def test_exclusive_create_even_after_audit(self):
        create = ledger.fresh

        def raced(page, raw):
            page.write_bytes(b'other writer')
            create(page, raw)

        with patch.object(ledger, 'fresh', raced), self.assertRaises(FileExistsError):
            self.repair()
        self.assertEqual((self.details / 'D1.md').read_bytes(), b'other writer')
