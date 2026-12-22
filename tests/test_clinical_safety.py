"""Regression checks for exact safety qualifiers and source attribution."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from knowledge_search import clinical_claim_links


class ClinicalSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.links = {row['claim_id']: row for row in clinical_claim_links(ROOT)['links']}

    def focus(self, claim_id, source_id):
        row = self.links[claim_id]
        self.assertEqual(row['status'], 'locator_recorded')
        self.assertFalse(row['permission_inferred'])
        matching, = [source for source in row['sources'] if source['source_id'] == source_id]
        self.assertIn(row, clinical_claim_links(ROOT, source_id)['links'])
        for topic in row['topic_ids']:
            self.assertIn(row, clinical_claim_links(ROOT, topic=topic)['links'])
        return row['focused_text'], matching

    def test_emergency_timers_preserve_trigger_and_jurisdiction(self):
        seizure, _ = self.focus('emergency.seizure-five-minutes', 'medical:S282')
        self.assertIn('In England', seizure)
        self.assertIn('longer than is usual', seizure)
        self.assertIn('more than five minutes if their usual duration is unknown', seizure)
        anaphylaxis, _ = self.focus('emergency.anaphylaxis-repeat-five-minutes', 'medical:S177')
        self.assertIn('not improved after five minutes', anaphylaxis)
        self.assertIn('never delays the initial emergency call', anaphylaxis)
        heat, _ = self.focus('emergency.heat-30-minute-criterion', 'medical:S295')
        self.assertIn('immediately, including confusion or collapse', heat)
        self.assertIn('still unwell after 30 minutes', heat)
        stroke, _ = self.focus('emergency.stroke-resolved-24h', 'medical:S275')
        self.assertIn('even when they stop', stroke)
        self.assertIn('No clearance for older episodes', self.links['emergency.stroke-resolved-24h']['record']['applicability'])
        self.assertFalse(clinical_claim_links(ROOT, 'psychology:S282', claim_id='emergency.seizure-five-minutes')['links'])

    def test_medicine_product_scope_and_temporary_reversal(self):
        overdose, _ = self.focus('emergency.naloxone-temporary', 'medical:S1028')
        self.assertIn('temporary', overdose)
        self.assertIn('does not cancel the ambulance', overdose)
        endometriosis, source = self.focus('endometriosis.leuprolide-duration', 'medical:S371')
        self.assertIn('12 months', endometriosis)
        self.assertEqual('historical_review_only', source['verification_status'])
        self.assertNotIn('verified_on', source)
        self.assertFalse(clinical_claim_links(ROOT, 'medical:S371', claim_id='endometriosis.elagolix-duration')['links'])
        for sid in ('medical:S278', 'medical:S280', 'medical:S288', 'medical:S562'):
            self.assertFalse(clinical_claim_links(ROOT, sid)['links'])
        emergency_note = (ROOT / 'knowledge/clinical/EMERGENCY.md').read_text(encoding='utf-8')
        self.assertIn('child aged one year or older', emergency_note)
        self.assertNotIn('three-second hold', emergency_note)

    def test_family_age_time_and_eligibility_bounds(self):
        battery, source = self.focus('family.button-battery-honey', 'medical:S1279')
        self.assertIn('at least 12 months old', battery)
        self.assertIn('within the previous 12 hours', battery)
        self.assertIn('swallowing is safe', battery)
        self.assertIn('lithium coin cell', battery)
        self.assertIn('Do not delay emergency care', battery)
        self.assertIn('10 mL every ten minutes', source['focused_text'])
        self.assertIn('up to six doses', source['focused_text'])
        self.assertNotIn('lithium coin cell', source['focused_text'])
        fever, _ = self.focus('family.young-infant-fever-number', 'medical:S548')
        self.assertIn('younger than three months', fever)
        self.assertIn('38 C', fever)
        self.assertIn('39 C', fever)
        route, _ = self.focus('family.young-infant-fever-emergency-route', 'medical:S565')
        self.assertIn('if in England', route)
        febrile, _ = self.focus('family.first-febrile-seizure', 'medical:S554')
        self.assertIn('five minutes', febrile)
        self.assertIn('24 hours', febrile)
        self.assertFalse(clinical_claim_links(ROOT, 'medical:S1279', claim_id='family.fever-medicine-exclusions')['links'])

    def test_historical_pointers_are_inactive_navigation_sources(self):
        navigation = json.loads((ROOT / 'knowledge/clinical/navigation.json').read_text(encoding='utf-8'))
        active = {sid for topic in navigation['topics'] for sid in topic['source_ids']}
        pointers = {sid for topic in navigation['topics'] for sid in topic.get('bibliographic_source_ids', [])}
        held = {'S278', 'S280', 'S288', 'S562'}
        self.assertFalse(active & held)
        self.assertTrue(held <= pointers)
        self.assertTrue({'S1279', 'S1280'} <= active)


if __name__ == '__main__':
    unittest.main()
