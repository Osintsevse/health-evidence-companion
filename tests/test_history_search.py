"""Fictional file-ledger search cases. No patient data or network."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest


def _load(name):
    folder = Path(__file__).resolve().parents[1] / 'skills/health-record-import/scripts'
    spec = importlib.util.spec_from_file_location(name, folder / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = _load('file_ledger')
history = _load('history_search')


class HistorySearchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'synthetic'
        self.parent = ledger.initialize(self.root, 'demo')['base_id']
        self.fact = dict(event_date='2032-05-07', event_date_precision='day',
                         source_document_id='D1', source_kind='medical_document',
                         source_locator='synthetic page', review_status='verified_from_source')
        self.visit = dict(self.fact, entry_id='V1', entry_kind='encounter',
                          clinician_raw='Dr João Đévić', statement_raw='Fictional optometry visit')
        self.order = dict(self.fact, entry_id='M1', brand_raw='Quixéra',
                          inn_raw='Vextosin', prescriber_raw='Zafír', actual_use_status='unknown')
        self.change = dict(self.fact, target_table='medication_orders', target_entry_id='M1',
                           reason_raw='fixture', correction_authority='demo')
        doc = dict(document_kind='exam', document_date='2032-05-08', document_date_precision='day',
                   received_sha256='1'*64, storage_readback_status='bytes_verified')
        self.append('E-first', {
            'documents': [dict(doc, entry_id=k, original_filename=k+'.txt', remote_file_id=k)
                          for k in ('D1', 'D2')],
            'clinical_entries': [
                self.visit,
                dict(self.fact, entry_id='V2', entry_kind='recommendation', statement_raw='Repeat exam',
                     followup_raw='By midsummer', source_text='Recheck before solstice'),
                dict(self.fact, entry_id='V3', source_document_id='D2', entry_kind='follow_up',
                     statement_raw='Kontrola za dve nedelje', clinician_raw='María Berg')],
            'medication_orders': [self.order],
            'medication_use_events': [
                dict(self.fact, entry_id='U1', source_document_id=None, source_kind='owner_report',
                     source_text='Fictional non-initiation', event_type='not_started',
                     use_evidence='explicit_owner_report', product_identity_raw='Kvixera')],
        })

    def append(self, op, rows):
        event = dict(schema=ledger.FORMAT, record_id='demo', operation_id=op, parent=self.parent,
                     recorded_at='2034-02-11T12:00:00+00:00', rows=rows)
        self.parent = ledger.append(self.root, 'demo', event)['head']
        self.tables, _ = ledger.load(self.root, 'demo')

    def ids(self, query, aliases=None):
        return {h['entry_id'] for h in history.search(self.tables, query, aliases)}

    def test_name_text_and_follow_up(self):
        self.assertEqual(self.ids('JOAO Djevic'), {'V1'})
        self.assertEqual(self.ids('João Đévić'), {'V1'})
        self.assertEqual(self.ids('optometry'), {'V1'})
        self.assertEqual(self.ids('zafir'), {'M1'})
        self.assertEqual(self.ids('kontrola'), {'V3'})
        self.assertEqual(self.ids('recommendation'), {'V2'})
        self.assertEqual(self.ids('follow-up'), {'V3'})
        result, = history.search(self.tables, 'solstice midsummer')
        self.assertEqual(result['matched_fields'], ['followup_raw', 'source_text'])
        self.assertNotIn('source_text', result)
        self.assertNotIn('midsummer', str(result))

    def test_dates_are_atomic_and_keep_their_roles(self):
        self.assertEqual(self.ids('07.05.2032'), self.ids('2032-05-07'))
        self.assertEqual(self.ids('2032-05-07'), {'V1', 'V2', 'V3', 'M1', 'U1'})
        self.assertEqual(self.ids('2032-05-08'), {'D1', 'D2'})
        self.assertFalse(self.ids('05.07.2032'))
        self.assertFalse(self.ids('2034-02-11'))
        self.tables['clinical_entries'][0].update(event_date='2032-05', event_date_precision='month')
        self.assertNotIn('V1', self.ids('2032-05-01'))
        self.assertIn('V1', self.ids('2032-05'))

    def test_document_join_requires_a_common_active_source(self):
        hits = history.search(self.tables, 'Djevic Vextosin midsummer')
        self.assertEqual({r['entry_id'] for r in hits}, {'V1', 'M1', 'V2'})
        self.assertTrue(all(r['match_scope'] == 'document' and r['source_document_id'] == 'D1'
                            for r in hits))
        self.assertFalse(self.ids('Berg Quixera'))
        self.assertFalse(self.ids('Djevic Kvixera'))
        self.tables['documents'][0]['record_status'] = 'superseded'
        self.assertFalse(self.ids('Djevic Vextosin'))

    def test_aliases_are_explicit_local_and_non_destructive(self):
        aliases = {'Kvixera': ['Quixera', 'Quix drop'], 'eye care': ['João Đévić']}
        before = copy.deepcopy(self.tables)
        self.assertEqual(self.ids('Kvixera'), {'U1'})
        self.assertEqual(self.ids('Quix drop', aliases), {'M1', 'U1'})
        self.assertFalse(self.ids('Quix', aliases))
        self.assertFalse(self.ids('Quixerae', aliases))
        self.assertEqual(self.ids('eye care Kvixera', aliases), {'M1', 'V1'})
        hit, = history.search(self.tables, 'eye care', aliases)
        self.assertEqual(hit['alias_fields'], ['clinician_raw'])
        self.assertEqual(hit['match_scope'], 'row')
        self.assertFalse(self.ids('eye care'))
        self.assertEqual(before, self.tables)

    def test_replay_replacement_and_retraction_past_stale_index(self):
        ledger.build_index(self.root, 'demo')
        self.append('E-next', {
            'corrections': [dict(self.change, entry_id='C1', replacement_entry_id='M2')],
            'medication_orders': [dict(self.order, entry_id='M2', brand_raw='Lurixana')]})
        self.assertFalse(self.ids('Quixera'))
        self.assertEqual(self.ids('Lurixana'), {'M2'})
        self.append('E-last', {'corrections': [
            dict(self.change, entry_id='C2', target_entry_id='M2', replacement_entry_id=None)]})
        self.assertFalse(self.ids('Lurixana'))
        self.assertFalse(self.ids('Vextosin'))

    def test_pending_and_unverified(self):
        self.tables['clinical_entries'][0]['review_status'] = 'needs_review'
        hit, = history.search(self.tables, 'optometry')
        self.assertEqual(hit['review_status'], 'needs_review')
        self.tables['imports'][0]['ledger_readback_status'] = 'pending'
        self.assertFalse(self.ids('optometry'))
        self.tables['imports'][0].update(state='staged', ledger_readback_status='rows_verified')
        self.assertFalse(self.ids('optometry'))

    def test_explicit_local_specialty_tags(self):
        hits = history.search(self.tables, 'oculist Quixera', document_tags={'D1': ['Oculist']})
        self.assertEqual({h['entry_id'] for h in hits}, {'D1', 'M1'})
        self.assertIn('private_tag', next(h for h in hits if h['entry_id'] == 'D1')['matched_fields'])
        self.assertFalse(history.search(self.tables, 'oculist Quixera'))
        with self.assertRaises(ValueError):
            history.search(self.tables, 'oculist', document_tags={'gone': ['Oculist']})

    def test_invalid_queries_and_aliases(self):
        for query, aliases in [('   ', None), ('*!', None), ('word', {'label': 'str'}),
                               ('word', {'a': ['x'], 'b': ['X']}), ('word', {'a': [None]})]:
            with self.subTest(query=query, aliases=aliases), self.assertRaises(ValueError):
                history.search(self.tables, query, aliases)
