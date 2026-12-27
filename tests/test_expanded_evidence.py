"""Structural review checks, using synthetic prompts and public sources only."""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from knowledge_search import search
from sync_references import MAP


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class ExpandedEvidenceTests(unittest.TestCase):
    def test_cross_specialty_search_in_standalone_explainer(self):
        # Synthetic Russian navigation prompts. No patient or account data.
        examples = [
            ('\u0440\u0435\u0446\u0438\u0434\u0438\u0432 \u044d\u043d\u0434\u043e\u043c\u0435\u0442\u0440\u0438\u043e\u043c\u044b', 'Endometrioma recurrence'),
            ('\u0412\u041f\u0427 16 \u0434\u0432\u043e\u0439\u043d\u043e\u0435 \u043e\u043a\u0440\u0430\u0448\u0438\u0432\u0430\u043d\u0438\u0435', 'Can a negative p16'),
            ('\u0443\u043f\u0430\u0434\u0430\u0446\u0438\u0442\u0438\u043d\u0438\u0431 \u0412\u041f\u0427 CIN2', 'Can a report of genital warts'),
            ('\u043a\u043e\u043b\u0435\u0441\u0435\u0432\u0435\u043b\u0430\u043c \u043a\u043e\u043d\u0442\u0440\u0430\u0446\u0435\u043f\u0446\u0438\u044f', 'Biliary symptoms during'),
            ('\u0430\u0442\u043e\u043c\u043e\u043a\u0441\u0435\u0442\u0438\u043d \u0441\u0430\u043b\u044c\u0431\u0443\u0442\u0430\u043c\u043e\u043b', 'Hay fever medicines'),
            ('\u0430\u0443\u0442\u0438\u0447\u043d\u043e\u0435 \u0432\u044b\u0433\u043e\u0440\u0430\u043d\u0438\u0435', 'Autistic burnout'),
            ('\u0421\u0414\u0412\u0413 \u041f\u041c\u0414\u0420', 'Premenstrual worsening'),
        ]
        root = ROOT / 'skills/health-explain/references'
        with tempfile.TemporaryDirectory() as tmp:
            for query, heading in examples:
                with self.subTest(heading=heading):
                    hits = search(root, query, 5, Path(tmp) / 'public.db')['results']
                    self.assertTrue(any(hit['heading'].startswith(heading) for hit in hits))

    def test_questions_link_to_reviewed_sources_and_fixtures(self):
        registry = {s['id']: s for s in load('knowledge/sources.json')}
        topics = [t for t in load('knowledge/clinical/navigation.json')['topics']
                  if t['id'].startswith('expanded-')]
        reviews = load('knowledge/clinical/source-review.json')['records']
        cases = {c['id']: c for c in load('evals/medical-expansion/cases.json')['cases']}
        reviewed = {c['source_id'] for c in reviews}
        selected = {c['source_id'] for c in reviews if c['local_key'].startswith('expanded-2026-12-')}
        self.assertGreaterEqual(len(topics), 23)
        seen = set()
        for topic in topics:
            body = (ROOT / topic['module']).read_text(encoding='utf-8')
            ids, fixtures = set(), set()
            for section in body.split('\n## ')[1:]:
                if section.startswith('Sources and reading limits'):
                    continue
                qid = section.split()[0].lower()
                case = 'expanded-' + qid
                self.assertNotIn(case, seen)
                seen.add(case)
                # The newer packet can have multiple focused cases per section.
                if qid.startswith(('rx-', 'post-')) and int(qid.split('-')[1]) >= 10:
                    related = [key for key in topic['evaluation_ids'] if key.startswith(case + '-')]
                    if topic['id'] == 'expanded-surgery':
                        related = {
                            'post-10': ['surgery-indication'],
                            'post-11': ['surgery-bilious'],
                            'post-12': ['surgery-remote'],
                            'post-13': ['surgery-old-study'],
                            'post-14': ['surgery-ws-therapy'],
                            'post-15': ['surgery-elective-pain'],
                        }[qid]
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
                self.assertIn(topic['module'], MAP[skill])
                for path in re.findall(r'\]\(([A-Z_]+\.md)\)', body):
                    self.assertIn('knowledge/clinical/' + path, MAP[skill], (skill, path))
        self.assertGreaterEqual(len(seen), 179)

    def test_specialty_matrix_and_operation_references(self):
        matrix = (ROOT / 'docs/specialty-coverage.md').read_text(encoding='utf-8')
        rows = [line.split('|') for line in matrix.splitlines()
                if re.match(r'^\| (EU|UK|US)\d', line)]
        self.assertEqual(len(rows), 335)
        self.assertEqual(len({(r[1], r[2]) for r in rows}), len(rows))
        for link in re.findall(r'\]\((\.\./knowledge/[^)]+)\)', matrix):
            self.assertTrue((ROOT / 'docs' / link.split('#')[0]).is_file(), link)
        for column in (4, 5):
            for row in rows:
                self.assertIn(row[column].strip(), {'Focus', 'Selected', 'Route', 'Gap'})
        text = (ROOT / 'knowledge/clinical/OPERATIONS.md').read_text(encoding='utf-8')
        rows = [line for line in text.splitlines() if line.startswith('| ') and '[S' in line]
        self.assertGreaterEqual(len(rows), 40)
        self.assertTrue(all('https://' in row for row in rows))

    def test_expanded_synthetic_navigation(self):
        with tempfile.TemporaryDirectory() as tmp:
            index = Path(tmp) / 'public.db'
            for item in load('evals/expanded-search.json')['queries']:
                with self.subTest(target=item['target']):
                    hits = search(ROOT, item['query'], 5, index)['results']
                    self.assertTrue(any(hit['heading'].startswith(item['target'] + ' ')
                                        for hit in hits))
