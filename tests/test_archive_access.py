"""Synthetic local entry points. No network or real medical data."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/health-record-import/scripts'
sys.path.insert(0, str(SCRIPTS))
try:
    import archive_access as access
finally:
    sys.path.pop(0)


class AccessTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.entry = self.root/'entry.json'
        self.config = self.root/'system/config.json'
        self.folder = self.root/'system/records'
        self.settings = self.root/'system/private.json'
        self.config.parent.mkdir()
        (self.root/'reader').mkdir()
        f = access.ledger
        base = f.initialize(self.folder, 'fiction')
        state = f.build_index(self.folder, 'fiction')['state']
        self.put(self.config, dict(record_id='fiction', ledger_format=f.FORMAT,
                                  authoritative_ledger='system/records/base.json', destination='.',
                                  history_settings='system/private.json', reader_folder='reader'))
        self.put(self.entry, dict(schema='archive-entry-v1', root='.', config='system/config.json',
                                  record_id='fiction', checkpoint=state))
        self.put(self.settings, dict(record_id='fiction', base_sha256=state['base_sha256'],
                                    aliases={'Optics': ['Lenticular']}, reviews={}))
        self.event = dict(schema=f.FORMAT, operation_id='E-green', parent=base['base_id'],
                          record_id='fiction', recorded_at='2031-04-02T09:00:00+00:00',
                          rows={'clinical_entries': [dict(
                              entry_id='P1', event_date='2031-04-01', event_date_precision='day',
                              review_status='verified_from_source', source_kind='owner_report',
                              source_locator='invented', source_text='Lenticular',
                              entry_kind='recommendation', statement_raw='Lenticular',
                              followup_raw='2031-05')]})

    def put(self, path, data):
        path.write_bytes(access.ledger.encode(data))

    def alter(self, path, **kwargs):
        self.put(path, {**access.ledger.read(path), **kwargs})

    def test_check_move_and_use(self):
        self.assertEqual(access.run(self.entry, 'check')['missing_details'], [])
        access.ledger.append(self.folder, 'fiction', self.event)
        with self.assertRaises(ValueError):
            access.run(self.entry, 'search', query='Optics')
        access.ledger.build_index(self.folder, 'fiction')
        pointer = self.root/'outside.json'
        self.alter(self.entry, root=str(self.root))
        shutil.copyfile(self.entry, pointer)
        self.assertEqual(access.run(pointer, 'repair-details')['created'], [])
        result = access.run(pointer, 'followups', as_of='2031-05-12')
        self.assertEqual(result['followups'][0]['status'], 'due')
        self.assertEqual(result['head'], 'E-green')
        self.assertFalse(result['cloud_verified'])
        p = subprocess.run([sys.executable, '-B', str(SCRIPTS/'archive_access.py'),
                            '--entry', str(pointer), 'search'], input='Optics\n', text=True,
                           capture_output=True, check=True)
        self.assertEqual(json.loads(p.stdout)['matches'][0]['entry_id'], 'P1')
        self.assertNotIn('Lenticular', p.stdout)

    def test_old_consistent_copy_is_rejected(self):
        snapshot = self.root/'older'
        shutil.copytree(self.config.parent, snapshot)
        access.ledger.append(self.folder, 'fiction', self.event)
        new_state = access.ledger.build_index(self.folder, 'fiction')['state']
        self.alter(self.entry, checkpoint=new_state)
        self.assertEqual(access.run(self.entry, 'check')['event_count'], 1)
        self.alter(self.config, authoritative_ledger='older/records/base.json')
        with self.assertRaises(ValueError):
            access.run(self.entry, 'check')

    def test_conflicts(self):
        for path, fields in (
            (self.entry, {'record_id': 'wrong'}),
            (self.entry, {'config': '../outside.json'}),
            (self.settings, {'base_sha256': 'wrong'}),
            (self.settings, {'record_id': 'other'}),
            (self.config, {'destination': str(self.root.parent)}),
            (self.config, {'authoritative_ledger': 'legacy.db'}),
            (self.config, {'ledger_format': 'retired'}),
            (self.config, {'reader_folder': '../reader'}),
        ):
            with self.subTest(fields=fields):
                original = path.read_bytes()
                self.alter(path, **fields)
                with self.assertRaises(ValueError):
                    access.run(self.entry, 'check')
                path.write_bytes(original)

    def test_reader_cannot_write_under_the_ledger(self):
        for path in ('system/records', 'system/records/events', 'system/records/pages'):
            with self.subTest(reader=path):
                self.alter(self.config, reader_folder=path)
                with self.assertRaises(ValueError):
                    access.run(self.entry, 'repair-details')
                self.assertFalse((self.root/path/'details').exists())
        self.assertTrue(access.ledger.verify(self.folder, 'fiction')['verified'])

    def test_writer_and_damaged_page(self):
        (self.folder/'.writer').mkdir()
        with self.assertRaises(ValueError):
            access.run(self.entry, 'check')
        (self.folder/'.writer').rmdir()
        access.ledger.append(self.folder, 'fiction', self.event)
        access.ledger.build_index(self.folder, 'fiction')
        next((self.folder/'pages').glob('*.json')).write_bytes(b'{}')
        with self.assertRaises(ValueError):
            access.run(self.entry, 'search', query='Optics')
