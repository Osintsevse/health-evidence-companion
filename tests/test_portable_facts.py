"""Synthetic rows only."""
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
from unittest.mock import patch
import unittest

script = Path(__file__).resolve().parents[1] / 'skills/health-record-import/scripts/portable_facts.py'
spec = importlib.util.spec_from_file_location('portable_facts', script)
facts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(facts)


class PortableFactsTests(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE imports (record_id, import_id, state, ledger_readback_status);
            INSERT INTO imports VALUES ('demo','ok','committed','rows_verified'),
                ('demo','draft','staged','rows_verified'), ('demo','pending','committed','pending');
        """)
        for table in (*facts.KEYS, 'corrections'):
            c = facts.CONTRACT
            cols = c['common_columns'] + c['fact_columns'] + c['tables'][table]['columns']
            db.execute('CREATE TABLE ' + table + ' (' + ','.join(cols) + ', private_extra)')
        db.execute('BEGIN')

    def add(self, key, table='observations', **fields):
        row = dict(entry_id=key, record_status='active', import_id='ok',
                   review_status='verified_from_source', private_extra='omit', source_text='omit')
        if table == 'observations':
            row.update(analyte_name_raw='Glucose', raw_value='<4', unit_raw='mmol/L',
                       event_date='2025', event_date_precision='year', comparator='<')
        row.update(fields)
        self.db.execute('INSERT INTO ' + table + ' (' + ','.join(row) + ') VALUES (' +
                        ','.join('?' for _ in row) + ')', list(row.values()))

    def get(self, table='observations'):
        idx, pages = facts.project(self.db, 'demo', table)
        snap = json.loads(idx)['snapshot']
        return idx, pages, lambda term: facts.lookup(idx, pages.__getitem__, term,
                                                      expected_snapshot=snap, table=table)

    def test_scope_and_corrections(self):
        self.add('old')
        self.add('new', import_id='draft')
        self.add('unconfirmed', import_id='pending')
        self.add('edit', 'corrections', target_table='observations',
                 target_entry_id='old', replacement_entry_id='new')
        row, = self.get()[2]('\u0433\u043b\u044e\u043a\u043e\u0437\u0430')['rows']
        self.assertEqual(row['entry_id'], 'old')
        self.assertTrue(row['check_correction_history'])
        self.assertNotIn('private_extra', row)
        self.assertNotIn('source_text', row)
        self.assertEqual((row['event_date_precision'], row['comparator'], row['unit_raw']),
                         ('year', '<', 'mmol/L'))
        self.db.execute("UPDATE imports SET state='committed' WHERE import_id='draft'")
        self.assertEqual([r['entry_id'] for r in self.get()[2]('glukoza')['rows']], ['new'])

    def test_unreviewed_and_incompatible_values_remain_distinct(self):
        self.add('a')
        self.add('b', analyte_name_raw='Glukoza', unit_raw='mg/dL', review_status='needs_review')
        self.add('c', analyte_name_raw='Synthetic', analyte_id='TESTCODE', analyte_mapping_status='verified')
        _, _, lookup = self.get()
        self.assertEqual({r['unit_raw'] for r in lookup('Glucose')['rows']}, {'mg/dL', 'mmol/L'})
        self.assertEqual(lookup('testcode')['rows'][0]['entry_id'], 'c')
        self.assertEqual(lookup('unlisted')['status'], 'no_matching_route')

    def test_incomplete_and_cross_snapshot(self):
        for i in range(34):
            self.add(str(i))
        idx, pages, lookup = self.get()
        self.assertEqual(len(lookup('glucose')['rows']), 34)
        with self.assertRaises(ValueError):
            facts.lookup(idx, pages.get, 'glucose', expected_snapshot='other', table='observations')
        name = list(pages)[-1]
        pages[name] += b' '
        with self.assertRaises(ValueError):
            lookup('glucose')
        del pages[name]
        with self.assertRaises(KeyError):
            lookup('glucose')

    def test_explicit_retraction_and_unknown_category(self):
        self.add('e', 'clinical_entries', entry_kind='visit')
        self.add('unknown', 'clinical_entries')
        self.add('c', 'corrections', target_table='clinical_entries', target_entry_id='e')
        idx, pages, lookup = self.get('clinical_entries')
        self.assertEqual(lookup('visit')['status'], 'no_matching_route')
        self.assertEqual(json.loads(idx)['count'], 1)
        self.assertEqual(json.loads(idx)['routes'][0]['terms'], [])

    def test_file_reader_without_sqlite(self):
        with patch.dict(sys.modules, {'sqlite3': None}):
            reader = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(reader)
            keys = reader.terms('observations', {'analyte_name_raw': 'glukoza',
                                                 'analyte_mapping_status': 'unknown'})
            self.assertIn('lab.glucose', keys)

    def test_language_routes_only_for_lab_candidates(self):
        self.add('a', analyte_name_raw='Glukoza')
        self.add('b', analyte_name_raw='HDL holesterol')
        self.add('c', analyte_name_raw='non-HDL holesterol')
        self.add('d', 'medication_orders', brand_raw='Glukoza')
        _, _, lookup = self.get()
        for label in ['\u0413\u043b\u044e\u043a\u043e\u0437\u0430', '\u0413\u043b\u0443\u043a\u043e\u0437\u0430', 'Glucose', 'lab.glucose']:
            row, = lookup(label)['rows']
            self.assertEqual(row['analyte_name_raw'], 'Glukoza')
            self.assertIsNone(row['analyte_id'])
        self.assertEqual([r['entry_id'] for r in lookup('\u0425\u043e\u043b\u0435\u0441\u0442\u0435\u0440\u0438\u043d \u041b\u041f\u0412\u041f')['rows']], ['b'])
        self.assertEqual([r['entry_id'] for r in lookup('\u0425\u0421 \u043d\u0435-\u041b\u041f\u0412\u041f')['rows']], ['c'])
        self.assertEqual(self.get('medication_orders')[2]('\u0413\u043b\u044e\u043a\u043e\u0437\u0430')['status'], 'no_matching_route')

    def test_owner_and_table(self):
        self.add('one', 'medication_orders', brand_raw='Example')
        self.add('two', 'medication_use_events', product_identity_raw='Example', event_type='not_started')
        self.assertEqual(self.get('medication_orders')[2]('Example')['rows'][0]['entry_id'], 'one')
        self.assertEqual(self.get('medication_use_events')[2]('Example')['rows'][0]['event_type'], 'not_started')
        with self.assertRaises(ValueError):
            self.get('imports')
        self.db.execute("INSERT INTO imports VALUES ('other','extra','committed','rows_verified')")
        with self.assertRaises(ValueError):
            self.get()
