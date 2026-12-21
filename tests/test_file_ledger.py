"""Synthetic file archive, no external access."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

script = Path(__file__).resolve().parents[1]/'skills/health-record-import/scripts/file_ledger.py'
spec = importlib.util.spec_from_file_location('file_ledger', script)
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)


class FileLedgerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)/'private'
        self.base = f.initialize(self.root, 'demo')
        self.event = dict(schema=f.FORMAT, record_id='demo', operation_id='E-1',
                          parent=self.base['base_id'], recorded_at='2025-03-03T12:00:00+00:00',
                          rows={'observations': [dict(entry_id='A', event_date=None, event_date_precision='unknown',
                              source_kind='owner_report', source_locator='synthetic line 1', source_text='example',
                              review_status='user_confirmed', analyte_name_raw='Glucose', raw_value='<4',
                              comparator='<', unit_raw='mmol/L')]})

    def add(self):
        return f.append(self.root, 'demo', self.event)

    def test_idempotent_and_stale(self):
        f.build_index(self.root, 'demo')
        self.assertEqual(self.add(), self.add())
        with self.assertRaises(ValueError):
            f.verify(self.root, 'demo')
        index = f.build_index(self.root, 'demo')
        self.assertIn('glucose', index['sections']['observations']['by_term'])
        self.assertEqual(f.verify(self.root, 'demo')['events'], 1)
        self.event['rows']['observations'][0]['raw_value'] = '5'
        with self.assertRaises(ValueError):
            self.add()
        with self.assertRaises(ValueError):
            f.load(self.root, 'different')

    def test_conflict_and_corrupt_input(self):
        self.add()
        fork = dict(self.event, operation_id='E-other')
        f.fresh(self.root/'events/E-other.json', f.encode(fork))
        with self.assertRaises(ValueError):
            f.load(self.root, 'demo')
        with self.assertRaises(ValueError):
            f.decode(b'{"x":1,"x":2}')

    def test_invalid_event_does_not_write(self):
        row = self.event['rows']['observations'][0]
        row['source_document_id'] = 'missing'
        with self.assertRaises(ValueError):
            self.add()
        self.assertFalse(list((self.root/'events').iterdir()))
        self.event['operation_id'] = '../bad'
        with self.assertRaises(ValueError):
            self.add()

    def test_replace_and_preserve(self):
        self.add()
        row = self.event['rows']['observations'][0]
        common = {k: v for k, v in row.items() if k in f.columns('corrections')}
        replacement = dict(row, entry_id='B', raw_value='5', comparator=None)
        change = dict(common, entry_id='C', target_table='observations', target_entry_id='A',
                      reason_raw='synthetic correction', correction_authority='owner')
        self.event.update(operation_id='E-2', parent='E-1', rows={'corrections':[change]})
        with self.assertRaises(ValueError):
            self.add()
        change['replacement_entry_id'] = 'B'
        with self.assertRaises(ValueError):
            self.add()
        self.event['rows']['observations'] = [replacement]
        self.add()
        tables, _ = f.load(self.root, 'demo')
        self.assertEqual(len(tables['observations']), 2)
        self.assertEqual(list(f.effective(tables, 'observations')), ['B'])
        self.event.update(operation_id='E-3', parent='E-2', rows={'corrections':[
            dict(change, entry_id='D', target_entry_id='B', replacement_entry_id=None)]})
        self.add()
        self.assertFalse(f.effective(f.load(self.root, 'demo')[0], 'observations'))

    def test_missing_indexed_event(self):
        self.add()
        f.build_index(self.root, 'demo')
        (self.root/'events/E-1.json').rename(self.root/'lost.json')
        with self.assertRaises(ValueError):
            f.build_index(self.root, 'demo')

    def test_bad_shape_before_publish(self):
        row = self.event['rows']['observations'][0]
        for field, value in [('numeric_value', True), ('numeric_value', 'NaN'),
                             ('analyte_name_raw', ['x']), ('issued_date', '2026-02-31')]:
            original = dict(row)
            row[field] = value
            with self.assertRaises(ValueError):
                self.add()
            row.clear()
            row.update(original)
        self.assertFalse(list((self.root/'events').iterdir()))

    def test_lost_terms(self):
        self.add()
        index = f.build_index(self.root, 'demo')
        index['sections']['observations']['by_term'] = {}
        (self.root/'index.json').write_bytes(f.encode(index))
        with self.assertRaises(ValueError):
            f.verify(self.root, 'demo')

    def test_lost_tail_and_index(self):
        self.add()
        f.build_index(self.root, 'demo')
        (self.root/'events/E-1.json').rename(self.root/'lost.json')
        (self.root/'index.json').rename(self.root/'old.json')
        with self.assertRaises(ValueError):
            f.build_index(self.root, 'demo')

    def test_tamper(self):
        self.add()
        f.build_index(self.root, 'demo')
        next((self.root/'pages').glob('*.json')).write_bytes(b'{}')
        with self.assertRaises(ValueError):
            f.verify(self.root, 'demo')
        (self.root/'tables/imports.json').write_bytes(b'[{}]')
        with self.assertRaises(ValueError):
            f.load(self.root, 'demo')
