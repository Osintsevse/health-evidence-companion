"""Source-only numbered medical claim links and their evidence boundaries."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import knowledge_search as search


class NumberedClaimsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.notes = self.root / 'knowledge'
        clinical = self.notes / 'clinical'
        clinical.mkdir(parents=True)
        for name in ('clinical/navigation.json', 'clinical/source-use-policy.json', 'source-catalog.json'):
            shutil.copyfile(ROOT / 'knowledge' / name, self.notes / name)
        self.manifest = self.notes / 'numbered-claim-review.json'
        data = json.loads((ROOT / 'knowledge/numbered-claim-review.json').read_text(encoding='utf-8'))
        self.claim = next(row for row in data['claims'] if row['claim_id'] == 'medical-note.biotin-troponin')
        self.note = self.notes / self.claim['module']
        shutil.copyfile(ROOT / 'knowledge' / self.note.name, self.note)
        self.save()

    def save(self):
        self.claim['review_sha256'] = search.clinical_digest({
            key: value for key, value in self.claim.items() if key != 'review_sha256'})
        self.manifest.write_text(json.dumps({'schema': 'clinical-claim-review-v1', 'claims': [self.claim]}),
                                 encoding='utf-8')

    def test_both_directions_and_opt_in(self):
        key = self.claim['claim_id']
        direct, = search.claim_links(self.root, claim_id=key, include_numbered=True)['links']
        self.assertEqual(direct['status'], 'locator_recorded')
        self.assertEqual(direct['canonical_path'], 'knowledge/' + self.note.name)
        reverse = search.numbered_claim_links(self.root, 'medical:S852')['links']
        self.assertEqual(reverse, [direct])
        self.assertEqual(search.numbered_claim_links(self.root, topic=self.claim['topic_ids'][0])['links'], reverse)
        self.assertFalse(search.claim_links(self.root, claim_id=key)['links'])
        standalone = ROOT / 'skills/health-explain/references'
        self.assertFalse(search.claim_links(standalone, claim_id=key, include_numbered=True)['numbered_packet_available'])

    def test_stale_note_and_unsafe_filename(self):
        self.note.write_text(self.note.read_text(encoding='utf-8').replace('falsely low', 'altered'),
                             encoding='utf-8')
        row, = search.numbered_claim_links(self.root)['links']
        self.assertEqual(row['status'], 'review_stale')
        self.assertIsNone(row['focused_text'])
        self.claim['module'] = '../' + self.note.name
        self.save()
        with self.assertRaisesRegex(ValueError, 'Invalid clinical claim route'):
            search.numbered_claim_links(self.root)

    def test_allowlisted_longevity_prose(self):
        packet = json.loads((ROOT / 'knowledge/numbered-claim-review.json').read_text(encoding='utf-8'))
        self.claim = next(row for row in packet['claims'] if row['module'].startswith('longevity/'))
        module = self.claim['module']
        (self.notes / 'longevity').mkdir()
        shutil.copyfile(ROOT / 'knowledge' / module, self.notes / module)
        self.save()
        direct, = search.numbered_claim_links(self.root, claim_id=self.claim['claim_id'])['links']
        self.assertEqual(direct['canonical_path'], 'knowledge/' + module)
        self.assertEqual(direct['status'], 'locator_recorded')
        self.assertIn(direct, search.numbered_claim_links(self.root, direct['source_ids'][0])['links'])
        for invalid in ('longevity/99_UNREVIEWED.md', 'longevity/../00_INDEX.md', 'longevity/statistics.json'):
            self.claim['module'] = invalid
            self.save()
            with self.assertRaisesRegex(ValueError, 'Invalid clinical claim route'):
                search.numbered_claim_links(self.root)

    def test_all_sources_share_hold_and_reverse_lookup(self):
        catalog = json.loads((self.notes / 'source-catalog.json').read_text(encoding='utf-8'))
        secondary = next(r for r in catalog['records'] if r['qualified_id'] == 'medical:S851')
        extra = dict(self.claim['sources'][0], source_id=secondary['qualified_id'],
                     url=secondary['url'], verified_url=secondary['url'],
                     catalog_sha256=search.clinical_digest(secondary))
        self.claim['sources'].append(extra)
        self.save()
        original, = search.numbered_claim_links(self.root, secondary['qualified_id'])['links']
        self.assertEqual(original['source_ids'], ['medical:S852', 'medical:S851'])
        self.assertEqual(original['status'], 'locator_recorded')
        extra['review_hold'] = 'policy_hold'
        extra['hold_reason'] = 'Synthetic hold on one supporting source'
        extra['terms_checked_on'] = extra['verified_on']
        self.save()
        held, = search.numbered_claim_links(self.root, 'medical:S852')['links']
        self.assertEqual(held['status'], 'policy_hold')
        self.assertIsNone(held['passage'])
        self.assertEqual(held['sources'], [])
