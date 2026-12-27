"""Verify clinical coverage discovers locators without treating mentions as evidence."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import clinical_coverage
import knowledge_search


class ClinicalCoverageTests(unittest.TestCase):
    def test_umbilical_red_flags_and_incidental_echo_routes_stay_distinct(self):
        data = json.loads((ROOT / 'knowledge/clinical/routes.json').read_text(encoding='utf-8'))
        routes = {row['id']: row for row in data['routes']}
        urgent = ' '.join(routes['pediatrics-acute.umbilical']['escalation']).lower()
        for sign in ('persistent severe abdominal pain', 'nausea', 'vomiting', 'keep feeds down',
                     'increased swelling with skin colour change', 'pass stool', 'pass gas'):
            self.assertIn(sign, urgent)
        self.assertIn('any one', urgent)
        echo = ' '.join(routes['pediatrics-care.incidental-pfo']['escalation']).lower()
        self.assertNotIn('hernia', echo)
        self.assertIn('respiratory distress', echo)

    def test_baseline_clinical_followup_links_to_exact_evidence(self):
        def load(path):
            return json.loads((ROOT / path).read_text(encoding='utf-8'))

        report = load('docs/clinical-271-review.json')
        self.assertEqual(report['schema'], 'clinical-271-review-v1')
        self.assertEqual(report['baseline_commit'], '2697554')
        registry = {r['section_id']: r for r in load('docs/medical-section-review.json')['sections']}
        catalog = {r['qualified_id'] for r in load('knowledge/source-catalog.json')['records']}
        data = clinical_coverage.inventory(ROOT)
        sections = {s['section_id']: (m['canonical_module'], s) for m in data['topics'] + data['other_canonical_medical_notes']
                    for s in m['sections']}
        decisions = report['decisions']
        self.assertEqual(len(decisions), 271)
        self.assertEqual(len({r['section_id'] for r in decisions}), len(decisions))
        claim_ids = [cid for row in decisions for cid in row['claim_ids']]
        self.assertEqual(len(set(claim_ids)), len(claim_ids))
        ids = '\n'.join(sorted(r['section_id'] for r in decisions)) + '\n'
        self.assertEqual(hashlib.sha256(ids.encode()).hexdigest(),
                         '726dc7ea5dbee5cda283c0ab3cf3750e4b198f05336661d72861bd63b8f79cd5')
        revisited = [r for r in decisions if r.get('previous_reviews')]
        reviewed_ids = '\n'.join(sorted(r['section_id'] for r in revisited)) + '\n'
        self.assertEqual(hashlib.sha256(reviewed_ids.encode()).hexdigest(),
                         '94f9696e371e5c3dcde180835fe822f2b8aed7e631d31ec05e9a15a45327516c')
        for row in revisited:
            previous = row['previous_reviews'][0]
            self.assertEqual(previous['at_commit'], '998582f077cbb901de15b34e62fd85918256a57a')
            self.assertIn(previous['decision'], {'limited_access', 'needs_source', 'not_claim'})
            self.assertTrue(previous['reason'].strip())
            self.assertFalse(previous['claim_ids'])
            self.assertTrue(set(previous['source_ids']) <= catalog)
        for row in decisions:
            with self.subTest(section=row['section_id']):
                editorial = registry[row['section_id']]
                canonical_module, current = sections[row['section_id']]
                self.assertEqual(canonical_module, editorial['canonical_module'])
                self.assertEqual(editorial['kind'], 'clinical')
                self.assertEqual(editorial['content_sha256'], row['content_sha256'])
                self.assertEqual(current['content_sha256'], row['content_sha256'])
                self.assertIn(row['decision'], {'partial', 'mapped', 'limited_access', 'needs_source', 'not_claim'})
                self.assertEqual(row['decision'] in {'partial', 'mapped'}, bool(row['claim_ids']))
                self.assertTrue(set(row['source_ids']) <= catalog)
                self.assertTrue(all(s.partition(':')[0] in {'medical', 'psychology'} for s in row['source_ids']))
                self.assertEqual(len(row['claim_ids']), len(set(row['claim_ids'])))
                self.assertTrue(set(row['claim_ids']) <= set(current['recorded_claim_ids']))
                self.assertTrue(row['reason'].strip())

    def test_section_review_matches_current_canonical_sections(self):
        review = json.loads((ROOT / 'docs/medical-section-review.json').read_text(encoding='utf-8'))
        self.assertEqual(review['schema'], 'medical-section-review-v1')
        data = clinical_coverage.inventory(ROOT)
        sections = {
            section['section_id']: (module['canonical_module'], section['content_sha256'])
            for module in data['topics'] + data['other_canonical_medical_notes']
            for section in module['sections']
        }
        records = review['sections']
        self.assertEqual(len(records), len(sections))
        self.assertEqual({
            row['section_id']: (row['canonical_module'], row['content_sha256'])
            for row in records
        }, sections)
        for row in records:
            with self.subTest(section=row['section_id']):
                self.assertEqual(set(row), {
                    'section_id', 'canonical_module', 'content_sha256',
                    'kind', 'assessment', 'remaining',
                })
                self.assertIn(row['kind'], {'clinical', 'method', 'workflow', 'navigation', 'bibliography'})
                self.assertTrue(row['assessment'].strip())
                self.assertTrue(row['remaining'].strip())
                if row['canonical_module'] == 'knowledge/clinical/CLINICAL_INDEX.md':
                    self.assertEqual(row['kind'], 'navigation')

    def test_emergency_source_focus_keeps_age_and_diagnostic_limits(self):
        links = knowledge_search.clinical_claim_links(ROOT, claim_id='emergency.sepsis-recognition')['links']
        self.assertEqual(len(links), 1)
        link = links[0]
        self.assertEqual(link['status'], 'locator_recorded')
        self.assertEqual(link['source_ids'], ['medical:S286'])
        evidence, = link['sources']
        self.assertIn('ages five and older', evidence['limits'])
        self.assertIn('No score', evidence['limits'])
        self.assertIn('confusion', evidence['focused_text'])
        self.assertNotIn('pregnancy', evidence['focused_text'])

    def test_real_inventory_includes_all_topics_and_legacy_locator(self):
        data = clinical_coverage.inventory(ROOT)
        nav = json.loads((ROOT / 'knowledge/clinical/navigation.json').read_text(encoding='utf-8'))
        self.assertEqual({row['topic_id'] for row in data['topics']},
                         {row['id'] for row in nav['topics']})
        other = {row['canonical_module']: row['sections']
                 for row in data['other_canonical_medical_notes']}
        geroscience = other['knowledge/longevity/20_GEROSCIENCE_EVIDENCE.md']
        mapped = [section for section in geroscience if 'geroscience-5' in section['recorded_claim_ids']]
        self.assertEqual(len(mapped), 1)
        self.assertTrue(mapped[0]['heading_path'][-1].startswith('medical:S779 '))
        self.assertNotIn('text', mapped[0])
        self.assertFalse(any(path.startswith(('knowledge/templates/', 'knowledge/psychology/'))
                             for path in other))
        statuses = data['claim_link_statuses']
        numbered = knowledge_search.numbered_claim_links(ROOT)['links']
        for link in numbered:
            with self.subTest(claim=link['claim_id']):
                if link['status'] != 'locator_recorded':
                    continue
                matching = [section for section in other[link['canonical_path']]
                            if link['claim_id'] in section['recorded_claim_ids']]
                self.assertEqual(len(matching), 1)
                self.assertEqual(matching[0]['heading_path'][-1], link['note_section'])
                self.assertFalse(any(link['claim_id'] in section['recorded_claim_ids']
                                     for topic in data['topics'] for section in topic['sections']))
        for topic in data['topics']:
            for section in topic['sections']:
                self.assertTrue(all(statuses[cid] == 'locator_recorded'
                                    for cid in section['recorded_claim_ids']))
        held = {cid for cid, status in statuses.items() if status == 'policy_hold'}
        self.assertTrue(held)
        topic_ids = {cid for topic in data['topics'] for cid in topic['recorded_topic_claim_ids']}
        self.assertTrue(held <= topic_ids)

    def test_mixed_domains_unknown_ids_and_metadata_mentions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            clinical = root / 'knowledge/clinical'
            psychology = root / 'knowledge/psychology'
            templates = root / 'knowledge/templates'
            for folder in (clinical, psychology, templates):
                folder.mkdir(parents=True)
            (root / 'knowledge/00_KNOWLEDGE_POLICY.md').write_text('# Policy\n', encoding='utf-8')
            (clinical / 'TEST.md').write_text(
                '# Example\n\nS100 psychology:S100 medical:S99999 https://example.org/S200\n',
                encoding='utf-8')
            (psychology / 'TEST.md').write_text('# Psychology\nS100\n', encoding='utf-8')
            (templates / 'TEST.md').write_text('# Template\nS100\n', encoding='utf-8')
            (clinical / 'navigation.json').write_text(json.dumps({'topics': [{
                'id': 'example', 'module': 'knowledge/clinical/TEST.md',
                'source_ids': ['S100'], 'route_ids': [],
            }]}), encoding='utf-8')
            (root / 'knowledge/source-catalog.json').write_text(json.dumps({'records': [
                {'qualified_id': 'medical:S100'}, {'qualified_id': 'psychology:S100'},
            ]}), encoding='utf-8')
            with patch.object(clinical_coverage, 'claim_links', return_value={'links': []}):
                data = clinical_coverage.inventory(root)
        section = data['topics'][0]['sections'][0]
        mention = section['source_mentions'][0]
        self.assertEqual(mention['line'], 3)
        self.assertEqual(mention['source_ids'], ['medical:S100', 'medical:S99999', 'psychology:S100'])
        self.assertEqual(mention['unknown_source_ids'], ['medical:S99999'])
        self.assertEqual(mention['status'], 'lexical_mentions_unverified')
        self.assertEqual(section['recorded_claim_ids'], [])
        self.assertEqual(section['claim_mapping_status'], 'individual_claim_mapping_unassessed')
        self.assertEqual(len(data['other_canonical_medical_notes']), 1)
        reverse = data['reverse_source_mentions']
        self.assertEqual(set(reverse), {'medical:S100', 'medical:S99999', 'psychology:S100'})
        for sid in reverse:
            locator = reverse[sid][0]
            self.assertEqual(locator['topic_ids'], ['example'])
            self.assertEqual(locator['canonical_module'], 'knowledge/clinical/TEST.md')
            self.assertEqual(locator['section_id'], section['section_id'])
            self.assertEqual(locator['content_sha256'], section['content_sha256'])
            self.assertEqual(locator['line'], mention['line'])
            self.assertEqual(locator['line_sha256'], mention['sha256'])
            self.assertEqual(locator['status'], 'lexical_mentions_unverified')
        self.assertFalse(reverse['medical:S99999'][0]['known_source_id'])
        self.assertTrue(reverse['psychology:S100'][0]['known_source_id'])
        self.assertEqual(len(data['review_queue']), 1)
        gap = data['review_queue'][0]
        self.assertEqual(gap['canonical_module'], 'knowledge/00_KNOWLEDGE_POLICY.md')
        self.assertEqual(gap['status'], 'no_inline_source_id_candidate')
        self.assertEqual(gap['evidence_status'], 'unassessed')


if __name__ == '__main__':
    unittest.main()
