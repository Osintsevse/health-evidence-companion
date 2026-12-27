"""Source and retrieval checks for public adult education, without clinical adjudication."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from knowledge_search import search
from source_review import trace_source
from sync_references import MAP


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class AdultEvidenceTests(unittest.TestCase):
    def test_questions_link_to_reviewed_sources_and_fixtures(self):
        registry = {s['id']: s for s in load('knowledge/sources.json')}
        topics = [t for t in load('knowledge/clinical/navigation.json')['topics']
                  if t['id'].startswith('adult-')]
        reviews = load('knowledge/clinical/source-review.json')['records']
        cases = {c['id']: c for c in load('evals/medical-expansion/cases.json')['cases']}
        reviewed = {c['source_id'] for c in reviews}
        selected = {c['source_id'] for c in reviews if c['local_key'].startswith('adult-2026-12-')}
        self.assertEqual(len(topics), 8)
        seen = set()
        for topic in topics:
            text = (ROOT / topic['module']).read_text(encoding='utf-8')
            ids, fixtures = set(), set()
            for section in text.split('\n## ')[1:]:
                if section.startswith('Sources and reading limits'):
                    continue
                qid = section.split()[0].lower()
                case = 'adult-' + qid
                self.assertNotIn(case, seen)
                seen.add(case)
                # The newer packet can have multiple focused cases per section.
                if (qid.startswith('uro-') and int(qid[4:]) >= 7
                        or qid.startswith('slp-') and int(qid[4:]) >= 5):
                    related = [key for key in topic['evaluation_ids'] if key.startswith(case + '-')]
                    self.assertTrue(related, qid)
                    fixtures.update(related)
                else:
                    fixtures.add(case)
                    self.assertIn('**Limits.**', section)
                    self.assertIn('**Recheck.**', section)
                    related = []
                links = re.findall(r'\[(S\d+)\]\((https://[^)]+)\)', section)
                self.assertTrue(links, qid)
                for sid, url in links:
                    self.assertEqual(url, registry[sid]['url'], qid)
                    self.assertIn(sid, reviewed if related else selected)
                    ids.add(sid)
                linked_ids = {sid for sid, _ in links}
                if related:
                    for key in related:
                        self.assertTrue(cases[key]['source_ids'], key)
                        self.assertLessEqual(set(cases[key]['source_ids']), linked_ids, key)
                else:
                    self.assertEqual(set(cases[case]['source_ids']), linked_ids)
            self.assertEqual(set(topic['source_ids']), ids)
            self.assertEqual(set(topic['evaluation_ids']), fixtures)
            for skill in topic['skills']:
                self.assertIn('knowledge/clinical/VERIFY_EVIDENCE.md', MAP[skill])
        self.assertGreaterEqual(len(seen), 36)

    def test_trace_has_qualified_ids_and_no_fictitious_installed_cases(self):
        catalog = load('knowledge/source-catalog.json')
        for wrong in ('psychology:S01', 'S428', 'medical:S999999999', '../S428'):
            with self.assertRaises(ValueError):
                trace_source(ROOT, catalog, wrong)
        review = trace_source(ROOT, catalog, 'medical:S974')
        self.assertIn('adult-dem-2', review['synthetic_cases'])
        self.assertIn('neuro.biomarker-genetics', review['routes'])
        self.assertIn('adult-dementia', review['topics'])
        self.assertTrue(review['reading_history'])
        installed = trace_source(ROOT / 'skills/health-contribute', catalog, 'medical:S974')
        self.assertIsNone(installed['synthetic_cases'])
        self.assertEqual(installed['topics'], review['topics'])

    def test_device_age_discrepancy_keeps_distinct_sources(self):
        for name in ('43_EVIDENCE_SLEEP_AGEING_REPRODUCTIVE', 'clinical/NEURO', 'clinical/DEMENTIA'):
            text = (ROOT / 'knowledge' / (name + '.md')).read_text(encoding='utf-8')
            record = next(line for line in text.splitlines() if '[S998]' in line)
            for token in ('50', '55', '[S428]', '[S974]', 'specialist'):
                self.assertIn(token, record)

    def test_synthetic_search_questions(self):
        # Curated regression checks, without modelling clinical reasoning.
        queries = load('evals/adult-search.json')['queries']
        with tempfile.TemporaryDirectory() as tmp:
            index = Path(tmp) / 'public.db'
            for item in queries:
                with self.subTest(target=item['target']):
                    results = search(ROOT, item['query'], 5, index)['results']
                    self.assertTrue(any(hit['heading'].startswith(item['target'] + ' ')
                                        for hit in results))
