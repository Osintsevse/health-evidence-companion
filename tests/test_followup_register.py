"""Synthetic follow-up windows. No account connection or real records."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest


script = Path(__file__).resolve().parents[1]/'skills/health-record-import/scripts/followup_register.py'
spec = importlib.util.spec_from_file_location('followup_register', script)
followups = importlib.util.module_from_spec(spec)
spec.loader.exec_module(followups)
ledger = followups.ledger
register = followups.build_register


def plan(key, **fields):
    row = dict(entry_id=key, entry_kind='planned_followup', statement_raw='Synthetic review',
               source_kind='owner_report', source_text='Synthetic input', source_locator='Example A',
               event_date='2032-01-02', event_date_precision='day', review_status='user_confirmed')
    row.update(fields)
    return row


class RegisterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/'private'
        self.head = ledger.initialize(self.root, 'synthetic')['base_id']

    def add(self, op, **rows):
        event = dict(schema=ledger.FORMAT, record_id='synthetic', operation_id=op,
                     parent=self.head, recorded_at='2032-01-03T13:00:00+00:00', rows=rows)
        self.head = ledger.append(self.root, 'synthetic', event)['head']
        return ledger.load(self.root, 'synthetic')[0]

    def test_kinds_and_precision(self):
        tables = self.add('E-1', clinical_entries=[
            plan('a', entry_kind='recommendation', followup_raw='2032-04'),
            plan('b', followup_raw='2033'),
            plan('c', entry_kind='encounter', completion_status_raw='completed',
                 followup_raw='2032-04-01'),
            plan('d', followup_raw='04/05/32'),
            plan('e', entry_kind='recommendation'),
            plan('f', entry_kind='encounter', completion_status_raw='completed'),
            plan('g', statement_raw='2032-04-05'),
            plan('h', followup_raw='2032-02-30')])
        baseline = copy.deepcopy(tables)
        result = {r['entry_id']: r for r in register(tables, '2032-04-05')}
        self.assertEqual(tables, baseline)
        self.assertEqual({k: r['status'] for k, r in result.items()},
                         dict(a='due', b='upcoming', c='window_passed_unconfirmed',
                              d='unspecified', e='needs_review', g='due', h='unspecified'))
        self.assertEqual((result['a']['start'], result['a']['precision']), ('2032-04', 'month'))
        self.assertEqual(result['b']['end'], '2033')
        self.assertIsNone(result['d']['start'])
        self.assertEqual(result['d']['label'], '04/05/32')
        self.assertEqual(result['a']['source_locator'], 'Example A')

    def test_reviewed_bounds_are_inclusive_and_independent_of_booking(self):
        tables = self.add('E-1', clinical_entries=[
            plan('a', followup_raw='After the rehearsal', completion_status_raw='scheduled'),
            plan('b'), plan('c')])
        evidence = 'Synthetic calendar note'
        reviews = dict(a=dict(start='2032-05-05', end='2032-05-08', evidence=evidence,
                              precision='approximate', label='Review window'),
                       b=dict(start='2032-05-08', evidence=evidence),
                       c=dict(end='2032-05-08', evidence=evidence))
        for day, statuses in [('04', ['upcoming']*3), ('05', ['due', 'upcoming', 'upcoming']),
                              ('08', ['due']*3), ('09', ['window_passed_unconfirmed', 'due',
                                                       'window_passed_unconfirmed'])]:
            result = register(tables, '2032-05-'+day, reviews)
            self.assertEqual([r['status'] for r in result], statuses)
            self.assertEqual(result[0]['label'], 'Review window')
            self.assertEqual(result[0]['evidence'], evidence)
            self.assertEqual(result[0]['followup_raw'], 'After the rehearsal')
            self.assertIsNone(result[1]['end'])
            self.assertIsNone(result[2]['start'])

    def test_disposition_requires_review_and_cannot_hide_a_conflict(self):
        tables = self.add('E-1', clinical_entries=[
            plan('a', completion_status_raw='completed'), plan('b'), plan('c'),
            plan('d', review_status='needs_review', completion_status_raw='completed'),
            plan('e', completion_status_raw='deferred')])
        reviews = {key: dict(status=value, evidence='Synthetic confirmation')
                   for key, value in [('b', 'completed'), ('c', 'deferred'), ('e', 'completed')]}
        self.assertEqual([r['status'] for r in register(tables, '2032-02-07', reviews)],
                         ['completed', 'completed', 'deferred', 'needs_review', 'needs_review'])

    def test_approximate_due_review_does_not_invent_a_start_day(self):
        tables = self.add('E-1', clinical_entries=[
            plan('a', entry_kind='recommendation', followup_raw='During the fair')])
        review = dict(status='due', assessed_on='2032-09-17', start=None, end='2032-09-22',
                      precision='approximate', evidence='Synthetic event in progress')
        for day, status in [('16', 'unspecified'), ('17', 'due'), ('22', 'due'),
                            ('23', 'window_passed_unconfirmed')]:
            row, = register(tables, '2032-09-'+day, {'a': review})
            self.assertIsNone(row['start'])
            self.assertEqual(row['assessed_on'], '2032-09-17')
            self.assertEqual(row['status'], status)
        for invalid in [dict(review, assessed_on='2032-09-23'), dict(review, start='2032-09-01'),
                        dict(review, end=None), dict(review, precision='day')]:
            with self.assertRaises(ValueError):
                register(tables, '2032-09-18', {'a': invalid})

    def test_effective_rows_only(self):
        self.add('E-1', clinical_entries=[plan('a'), plan('b')])
        changes = []
        for key, new in [('a', 'c'), ('b', None)]:
            common = {k: v for k, v in plan('fix-'+key).items() if k in ledger.columns('corrections')}
            changes.append(dict(common, target_table='clinical_entries', target_entry_id=key,
                                replacement_entry_id=new, correction_authority='owner',
                                reason_raw='Synthetic correction'))
        tables = self.add('E-2', clinical_entries=[plan('c')], corrections=changes)
        self.assertEqual([r['entry_id'] for r in register(tables, '2032-03-03')], ['c'])
        with self.assertRaises(ValueError):
            register(tables, '2032-03-03', {'a': dict(status='completed', evidence='outdated')})
        tables['imports'][-1]['ledger_readback_status'] = 'pending'
        self.assertEqual([r['entry_id'] for r in register(tables, '2032-03-03')], ['a', 'b'])

    def test_legacy_follow_up_is_visible_without_assuming_a_visit(self):
        tables = self.add('E-1', clinical_entries=[
            plan('a', entry_kind='follow_up', statement_raw='2032-04-05'),
            plan('b', entry_kind='follow-up', followup_raw='2032-04-05'),
            plan('c', entry_kind='followup', completion_status_raw='completed')])
        result = {r['entry_id']: r for r in register(tables, '2032-04-05')}
        self.assertEqual(result['a']['status'], 'needs_review')
        self.assertIsNone(result['a']['start'])
        self.assertEqual(result['b']['status'], 'due')
        self.assertEqual(result['c']['status'], 'needs_review')

    def test_invalid_reviews_fail_closed(self):
        tables = self.add('E-1', clinical_entries=[plan('a')])
        with self.assertRaises(ValueError):
            register(tables, '2032-01')
        for review in [dict(status='completed'), dict(status='due', evidence='demo'),
                       dict(start='2032-07-06', end='2032-07-05', evidence='demo'),
                       dict(start='2032-01', evidence='demo'), dict(unknown='typo', evidence='demo')]:
            with self.assertRaises(ValueError):
                register(tables, '2032-01-05', {'a': review})
