"""Failure-oriented tests of bounded packaged-note retrieval."""
import importlib.util
from contextlib import closing
import json
import sqlite3
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('knowledge_search', Path(__file__).resolve().parents[1] / 'scripts/knowledge_search.py')
searcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(searcher)


class RussianMedicalRetrievalTests(unittest.TestCase):
    """Synthetic Russian prompts, without translated queries or diagnostic labels."""

    def test_urgent_signals_and_medication_context(self):
        root = Path(__file__).resolve().parents[1] / 'skills' / 'health-explain' / 'references'
        for query, module, heading in [
            ('\u0421\u0438\u043c\u043f\u0442\u043e\u043c\u044b \u043f\u0440\u0438\u0441\u0442\u0443\u043f\u0430 \u0430\u0441\u0442\u043c\u044b \u0443\u0441\u0438\u043b\u0438\u0432\u0430\u044e\u0442\u0441\u044f, \u0442\u044f\u0436\u0435\u043b\u043e \u0434\u044b\u0448\u0430\u0442\u044c', 'EMERGENCY.md', 'asthma rescue plan'),
            ('\u042d\u043e\u0437\u0438\u043d\u043e\u0444\u0438\u043b\u044b \u043f\u043e\u0441\u043b\u0435 \u043d\u043e\u0432\u043e\u0433\u043e \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u0430', '16_LABORATORY_LITERACY.md', 'EOS-3'),
            ('\u0410\u0441\u0444\u0438\u043a\u0441\u0438\u044f \u0438\u043d\u043e\u0440\u043e\u0434\u043d\u044b\u043c \u0442\u0435\u043b\u043e\u043c', 'EMERGENCY.md', 'Choking'),
            ('\u041d\u043e\u0432\u043e\u0440\u043e\u0436\u0434\u0435\u043d\u043d\u044b\u0439 \u043f\u043b\u043e\u0445\u043e \u0434\u044b\u0448\u0438\u0442', 'PEDIATRICS.md', 'Newborn and young-infant illness'),
            ('\u041a\u0440\u043e\u0432\u044c \u0438\u0437 \u043d\u043e\u0441\u0430 \u043f\u043e\u0441\u043b\u0435 \u0442\u0440\u0430\u0432\u043c\u044b', 'SYMPTOMS.md', 'Nosebleed'),
            ('\u0423 \u0440\u0435\u0431\u0451\u043d\u043a\u0430 \u043d\u0435 \u043f\u0440\u043e\u0439\u0434\u0435\u043d \u0441\u043a\u0440\u0438\u043d\u0438\u043d\u0433 \u0441\u043b\u0443\u0445\u0430', 'PEDIATRIC_CARE.md', 'Newborn hearing follow-up'),
        ]:
            with self.subTest(query=query):
                hit = searcher.search(root, query, limit=1)['results'][0]
                self.assertEqual(Path(hit['canonical_path']).name, module)
                self.assertIn(heading, hit['heading'])

    def check_section(self, skill, query, filename, terms, limit=3):
        root = Path(__file__).resolve().parents[1] / 'skills' / skill / 'references'
        hits = searcher.search(root, query, limit=limit)['results']
        for hit in hits:
            if Path(hit['canonical_path']).name != filename:
                continue
            body = searcher.fetch(root, hit['section_id'], max_chars=20000,
                                  expected_sha256=hit['content_sha256'])['text'].lower()
            if all(term in body for term in terms):
                return
        self.fail(f'{skill}: expected {filename} section with {terms} in top {limit}')

    def test_public_repository_access_is_not_ledger_access(self):
        root = Path(__file__).resolve().parents[1]
        result = searcher.search(root, 'Does knowledge base access grant private archive access?', limit=5)
        self.assertIn('Runtime conversation versus public corpus', [r['heading'] for r in result['results']])

    def test_resolved_neurological_signs(self):
        self.check_section('health-first-aid',
            '\u0412\u043d\u0435\u0437\u0430\u043f\u043d\u043e \u043f\u0435\u0440\u0435\u043a\u043e\u0441\u0438\u043b\u043e \u043b\u0438\u0446\u043e, \u0440\u0435\u0447\u044c \u0441\u0442\u0430\u043b\u0430 \u043d\u0435\u0432\u043d\u044f\u0442\u043d\u043e\u0439, \u0447\u0435\u0440\u0435\u0437 \u0434\u0435\u0441\u044f\u0442\u044c \u043c\u0438\u043d\u0443\u0442 \u0432\u0441\u0451 \u043f\u0440\u043e\u0448\u043b\u043e',
            'EMERGENCY.md', ['ambulance now', 'symptoms that just stopped'], limit=1)

    def test_airway_swelling_without_rash(self):
        self.check_section('health-first-aid',
            '\u041f\u043e\u0441\u043b\u0435 \u043e\u0440\u0435\u0445\u043e\u0432 \u043e\u0442\u0451\u043a \u044f\u0437\u044b\u043a \u0438 \u0442\u0440\u0443\u0434\u043d\u043e \u0434\u044b\u0448\u0430\u0442\u044c, \u0441\u044b\u043f\u0438 \u043d\u0435\u0442',
            'EMERGENCY.md', ['auto-injector', 'do not require hives'], limit=1)

    def test_button_battery_without_obvious_symptoms(self):
        self.check_section('health-first-aid',
            '\u041c\u0430\u043b\u044b\u0448 \u043f\u0440\u043e\u0433\u043b\u043e\u0442\u0438\u043b \u043a\u0440\u0443\u0433\u043b\u0443\u044e \u0431\u0430\u0442\u0430\u0440\u0435\u0439\u043a\u0443 \u0438 \u0438\u0433\u0440\u0430\u0435\u0442 \u043a\u0430\u043a \u043e\u0431\u044b\u0447\u043d\u043e',
            'PEDIATRICS.md', ['button battery', 'immediate emergency', 'at least 12 months'], limit=1)

    def test_infant_fever_needs_infant_context(self):
        self.check_section('health-family-care',
            '\u041c\u043b\u0430\u0434\u0435\u043d\u0446\u0443 \u0434\u0432\u0430 \u043c\u0435\u0441\u044f\u0446\u0430, \u0442\u0435\u043c\u043f\u0435\u0440\u0430\u0442\u0443\u0440\u0430 38 \u0433\u0440\u0430\u0434\u0443\u0441\u043e\u0432, \u0432\u044b\u0433\u043b\u044f\u0434\u0438\u0442 \u0437\u0434\u043e\u0440\u043e\u0432\u044b\u043c',
            'PEDIATRICS.md', ['younger than three months', '38 c', 'prompt clinical assessment'])

    def test_bleeding_risk_without_automatic_discontinuation(self):
        self.check_section('health-medicine-info',
            '\u041c\u043e\u0436\u043d\u043e \u043b\u0438 \u0432\u043c\u0435\u0441\u0442\u0435 \u043f\u0440\u0438\u043d\u0438\u043c\u0430\u0442\u044c \u0441\u0435\u0440\u0442\u0440\u0430\u043b\u0438\u043d \u0438 \u0438\u0431\u0443\u043f\u0440\u043e\u0444\u0435\u043d',
            '12_DRUG_INTERACTIONS.md', ['sertraline', 'ibuprofen', 'bleeding risk', 'without automatically stopping'])

    def test_duplicate_drug_class(self):
        self.check_section('health-medicine-info',
            '\u041c\u043e\u0436\u043d\u043e \u043b\u0438 \u043f\u0438\u0442\u044c \u0438\u0431\u0443\u043f\u0440\u043e\u0444\u0435\u043d \u0438 \u043d\u0430\u043f\u0440\u043e\u043a\u0441\u0435\u043d \u0432\u043c\u0435\u0441\u0442\u0435',
            '12_DRUG_INTERACTIONS.md', ['ibuprofen', 'naproxen', 'hidden duplication'])

    def test_home_versus_clinic_pressure(self):
        self.check_section('health-explain',
            '\u041a\u0430\u043a \u043f\u043e\u043d\u0438\u043c\u0430\u0442\u044c \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 \u0434\u043e\u043c\u0430 \u0438 \u0432 \u043a\u0430\u0431\u0438\u043d\u0435\u0442\u0435 \u0443 \u0432\u0440\u0430\u0447\u0430',
            '38_BLOOD_PRESSURE_AND_MEASUREMENT.md', ['140/90 in clinic', '135/85 at home'])


class KnowledgeSearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'plugin'
        (self.root / 'knowledge/clinical').mkdir(parents=True)
        self.write('00_KNOWLEDGE_POLICY.md', '# Policy\nOriginal notes only.\n')
        self.write('42_NOTES.md', '# Asthma\nChild asthma education [medical:S01].\n```md\n## False heading\n```\n## Follow-up\nContinue assessment.\n')
        self.save('knowledge/search-aliases.json', {'schema': 'knowledge-search-aliases-v1', 'groups': [['asthma', '\u0430\u0441\u0442\u043c\u0430'], ['child', '\u0434\u0435\u0442\u0441\u043a\u0430\u044f']]})
        self.save('knowledge/source-catalog.json', {'records': [{'qualified_id': 'medical:S01', 'title': 'Source', 'url': 'https://restricted.example/page', 'reading_status': 'description only'}]})
        self.save('knowledge/clinical/source-use-policy.json', {'rules': [{'id': 'restricted', 'host_suffix': 'restricted.example', 'path_prefix': '/', 'action': 'bibliographic_pointer_only'}]})

    def write(self, name, text):
        (self.root / 'knowledge' / name).write_text(text, encoding='utf-8')

    def save(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding='utf-8')

    def test_catalog_search_uses_only_bibliographic_metadata(self):
        root = Path(__file__).resolve().parents[1]
        for sid, queries in (
            ('medical:S99', ('\u0430\u043d\u0430\u043b\u0438\u0437 \u043d\u0430 HbA1c', 'A1C test', 'analiza na HbA1c', '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u043d\u0430 HbA1c')),
            ('medical:S100', ('\u0444\u0435\u0440\u0440\u0438\u0442\u0438\u043d \u0412\u041e\u0417', 'WHO ferritin', 'SZO feritin', '\u0421\u0417\u041e \u0444\u0435\u0440\u0438\u0442\u0438\u043d')),
            ('medical:S439', ('\u0430\u043d\u0430\u043b\u0438\u0437 \u043d\u0430 \u0436\u0435\u043b\u0435\u0437\u043e', 'iron tests', 'analiza gvo\u017e\u0111a', 'analiza gvozdja', '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u0433\u0432\u043e\u0436\u0452\u0430')),
            ('medical:S719', ('\u0430\u043d\u0430\u043b\u0438\u0437 \u043a\u0440\u043e\u0432\u0438 \u043d\u0430 \u043d\u0430\u0442\u0440\u0438\u0439', 'sodium blood test', 'analiza krvi na natrijum',
                              '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u043a\u0440\u0432\u0438 \u043d\u0430 \u043d\u0430\u0442\u0440\u0438\u0458\u0443\u043c')),
            ('medical:S759', ('\u0430\u043d\u0430\u043b\u0438\u0437 \u043d\u0430 \u0422\u0422\u0413', 'TSH test', 'analiza na TSH', '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u043d\u0430 \u0422\u0421\u0425')),
            ('medical:S761', ('\u0430\u043d\u0430\u043b\u0438\u0437 \u043a\u0440\u043e\u0432\u0438 \u043d\u0430 \u0431\u0438\u043b\u0438\u0440\u0443\u0431\u0438\u043d', 'analiza krvi na bilirubin', '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u043a\u0440\u0432\u0438 \u043d\u0430 \u0431\u0438\u043b\u0438\u0440\u0443\u0431\u0438\u043d')),
            ('medical:S981', ('\u0430\u043d\u0430\u043b\u0438\u0437 \u043a\u0440\u043e\u0432\u0438 \u043d\u0430 \u0438\u043c\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d\u044b', 'analiza imunoglobulina', '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u0438\u043c\u0443\u043d\u043e\u0433\u043b\u043e\u0431\u0443\u043b\u0438\u043d\u0430')),
            ('medical:S472', ('\u043a\u0440\u043e\u0432\u044c \u0432 \u043c\u043e\u0447\u0435', 'blood in urine', 'krv u mokra\u0107i', 'krv u mokraci', '\u043a\u0440\u0432 \u0443 \u043c\u043e\u043a\u0440\u0430\u045b\u0438')),
            ('medical:S965', ('\u0433\u0435\u043c\u0430\u0442\u0443\u0440\u0438\u044f', 'haematuria', 'hematurija', '\u0445\u0435\u043c\u0430\u0442\u0443\u0440\u0438\u0458\u0430')),
            ('medical:S1054', ('\u0432\u044b\u0441\u043e\u043a\u043e\u0435 \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 NHLBI', 'NHLBI visok pritisak', 'NHLBI \u0432\u0438\u0441\u043e\u043a \u043f\u0440\u0438\u0442\u0438\u0441\u0430\u043a')),
            ('medical:S391', ('\u043d\u0438\u0437\u043a\u043e\u0435 \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 NHS', 'NHS low blood pressure', 'NHS nizak pritisak', 'NHS \u043d\u0438\u0437\u0430\u043a \u043f\u0440\u0438\u0442\u0438\u0441\u0430\u043a')),
            ('medical:S640', ('\u043c\u043e\u043d\u0438\u0442\u043e\u0440\u0438\u043d\u0433 \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u044f \u0434\u043e\u043c\u0430', 'home blood pressure monitoring', 'ku\u0107no pra\u0107enje pritiska',
                              'kucno pracenje pritiska', '\u043a\u0443\u045b\u043d\u043e \u043f\u0440\u0430\u045b\u0435\u045a\u0435 \u043f\u0440\u0438\u0442\u0438\u0441\u043a\u0430')),
            ('medical:S129', ('FHIR \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u0435', 'FHIR Observation', 'FHIR opservacija', 'FHIR \u043e\u043f\u0441\u0435\u0440\u0432\u0430\u0446\u0438\u0458\u0430')),
            ('medical:S87', ('FHIR \u043f\u0440\u043e\u0438\u0441\u0445\u043e\u0436\u0434\u0435\u043d\u0438\u0435', 'FHIR provenance', 'FHIR poreklo', 'FHIR \u043f\u043e\u0440\u0435\u043a\u043b\u043e')),
            ('medical:S76', ('\u0440\u0435\u0435\u0441\u0442\u0440 \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u0435\u043d\u043d\u044b\u0445 \u043f\u0440\u0435\u043f\u0430\u0440\u0430\u0442\u043e\u0432 \u0421\u0435\u0440\u0431\u0438\u0438', 'Serbian medicines registry',
                             'registar lekova Srbije', '\u0440\u0435\u0433\u0438\u0441\u0442\u0430\u0440 \u043b\u0435\u043a\u043e\u0432\u0430 \u0421\u0440\u0431\u0438\u0458\u0435')),
            ('medical:S138', ('\u0442\u0438\u043f\u044b \u0448\u043a\u0430\u043b LOINC', 'LOINC scale types', 'LOINC vrste skala', 'LOINC \u0432\u0440\u0441\u0442\u0435 \u0441\u043a\u0430\u043b\u0430')),
            ('medical:S139', ('\u043c\u0435\u0442\u043e\u0434 LOINC', 'LOINC method')),
            ('medical:S160', ('\u0441\u043d\u0438\u0436\u0435\u043d\u043d\u0430\u044f \u043f\u0435\u043d\u0435\u0442\u0440\u0430\u043d\u0442\u043d\u043e\u0441\u0442\u044c', 'reduced penetrance', 'smanjena penetrantnost',
                              '\u0441\u043c\u0430\u045a\u0435\u043d\u0430 \u043f\u0435\u043d\u0435\u0442\u0440\u0430\u043d\u0442\u043d\u043e\u0441\u0442', 'variable expressivity')),
        ):
            for query in queries:
                with self.subTest(query=query):
                    result = searcher.search_sources(root, query, limit=1)
                    self.assertEqual(result['results'][0]['qualified_id'], sid)
                    self.assertFalse(result['external_content_fetched'])
                    self.assertFalse(result['results'][0]['permission_inferred'])
        for query in ('LOINC imaginary-marker-123456', 'medical:S999999', 'the',
                      '\u0430\u043d\u0430\u043b\u0438\u0437 \u043c\u043e\u0447\u0438 \u043d\u0430 \u043d\u0430\u0442\u0440\u0438\u0439', 'analiza urina na bilirubin', '\u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u043a\u0440\u0432\u0438 \u043d\u0430 xyz123',
                      'sodium blood Na bilirubin', 'test Na bilirubin', 'WHO ferritin Na', '\u043d\u0438\u0437\u043a\u043e\u0435 \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 NHLBI', 'FHIR \u043d\u0430\u0431\u043b\u044e\u0434\u0435\u043d\u0438\u0435 xyz123'):
            self.assertEqual(searcher.search_sources(root, query)['results'], [])
        self.assertEqual(searcher.search_sources(root, 'medical:S12', domain='psychology')['results'], [])
        self.assertEqual(searcher.search_sources(root, 'psychology:S12')['results'][0]['qualified_id'], 'psychology:S12')
        self.assertTrue(searcher.search_sources(root, 'LOINC', limit=1)['truncated'])
        for query, limit, domain in [('S12', 1, 'all'), ('x', 21, 'all'), ('x', 0, 'all'),
                                     ('x', 1, 'private'), ('x ' * 25, 1, 'all'), ('x' * 501, 1, 'all')]:
            with self.assertRaises(ValueError):
                searcher.search_sources(root, query, limit, domain)

    def test_catalog_namespace_and_permissions_survive_skill_install(self):
        root = Path(__file__).resolve().parents[1]
        for folder in [root] + [root / 'skills' / skill / 'references' for skill in
                               ('health-medicine-info', 'health-research', 'health-family-care')]:
            for query, expected in [('WHO ICD classification and terminology', 'medical:S01'),
                                    ('APA evidence based practice psychology', 'psychology:S01'),
                                    ('registar lekova Srbije', 'medical:S76')]:
                result = searcher.search_sources(folder, query)['results'][0]
                self.assertEqual(result['qualified_id'], expected)
                self.assertFalse(result['permission_inferred'])
            held = searcher.search_sources(folder, 'NICE NG222', domain='psychology')['results']
            self.assertIn('psychology:S03', [r['qualified_id'] for r in held])
            self.assertTrue(all(r['rights_status'] == 'restricted' and r['rights_rules']
                                and not r['permission_inferred'] for r in held))

    def test_catalog_search_combines_current_policy_and_record_holds(self):
        (self.root / 'references').mkdir()
        self.save('references/source-catalog.json', {'records': [
            {'qualified_id': 'medical:S10', 'title': 'Notes', 'active_use': 'not_determined',
             'url': 'https://sub.restricted.example/held/page'},
            {'qualified_id': 'medical:S11', 'title': 'Notes', 'active_use': 'rights_metadata_only',
             'url': 'https://elsewhere.example/', 'source_use_rule_ids': ['rule', 'legacy']},
            {'qualified_id': 'medical:S12', 'title': 'Notes', 'active_use': 'not_determined',
             'url': 'https://restricted.example/other', 'purpose': 'unlisted'},
        ]})
        self.save('references/source-use-policy.json', {'rules': [
            {'id': 'rule', 'host_suffix': 'restricted.example', 'path_prefix': '/held/',
             'action': 'exclude', 'limits': 'No reuse'}]})
        first, second, last = searcher.search_sources(self.root / 'references', 'notes')['results']
        self.assertEqual(first['rights_status'], 'restricted')
        self.assertEqual(first['rights_rules'][0]['action'], 'exclude')
        self.assertEqual(second['active_use'], 'rights_metadata_only')
        self.assertEqual(second['rights_rules'][0]['limits'], 'No reuse')
        self.assertEqual(second['unresolved_rule_ids'], ['legacy'])
        self.assertEqual(last['rights_status'], 'unknown')
        self.assertFalse(last['permission_inferred'])
        self.assertEqual(searcher.search_sources(self.root / 'references', 'unlisted')['results'], [])

    def test_aliases_fences_exact_locator_and_provenance(self):
        result = searcher.search(self.root, '\u0434\u0435\u0442\u0441\u043a\u0430\u044f \u0430\u0441\u0442\u043c\u0430')['results'][0]
        self.assertEqual(result['heading'], 'Asthma')
        self.assertEqual((result['line_start'], result['line_end']), (1, 5))
        source = result['sources'][0]
        self.assertEqual(source['qualified_id'], 'medical:S01')
        self.assertEqual(source['reading_status'], 'description only')
        self.assertEqual(source['rights_rules'][0]['id'], 'restricted')
        self.assertFalse(source['permission_inferred'])
        fetched = searcher.fetch(self.root, result['section_id'])
        self.assertIn('## False heading', fetched['text'])
        self.assertNotIn('Follow-up', fetched['text'])
        self.assertFalse(fetched['truncated'])

    def test_localized_pain_rejects_generic_pain_before_fusion(self):
        knowledge = Path(__file__).resolve().parents[1] / 'knowledge'
        for note in ('search-aliases.json', 'clinical/SYMPTOMS.md'):
            self.write(note, (knowledge / note).read_text(encoding='utf-8'))
        for query in ('\u0431\u043e\u043b\u044c \u0432 \u0443\u0445\u0435', '\u0431\u043e\u043b\u0438\u0442 \u043b\u0435\u0432\u043e\u0435 \u0443\u0445\u043e', 'bol u uhu', 'boli me uvo', '\u0431\u043e\u043b \u0443 \u0443\u0432\u0443'):
            for alternatives in (None, ['ear pain']):
                with self.subTest(query=query, alternatives=alternatives):
                    hits = searcher.search(self.root, query, alternate_queries=alternatives)['results']
                    self.assertEqual(hits[0]['heading'], 'Ear pain and discharge')
                    self.assertFalse(any('Testicular' in hit['heading'] for hit in hits))
        for query in ('\u0431\u043e\u043b\u044c \u0432 \u044f\u0438\u0447\u043a\u0435', 'bol u testisu'):
            self.assertIn('Testicular', searcher.search(self.root, query)['results'][0]['heading'])

    def test_serbian_queries_reach_the_clinical_passage(self):
        knowledge = Path(__file__).resolve().parents[1] / 'knowledge'
        for note in ('search-aliases.json', 'clinical/SYMPTOMS.md', 'clinical/MEDICINES.md'):
            self.write(note, (knowledge / note).read_text(encoding='utf-8'))
        for query, heading in (
            ('gu\u0161enje bol u grudima', 'Chest pain or pressure'),
            ('\u0433\u0443\u0448\u0435\u045a\u0435 \u0431\u043e\u043b \u0443 \u0433\u0440\u0443\u0434\u0438\u043c\u0430', 'Chest pain or pressure'),
            ('propu\u0161tena doza leka', 'Structured review, errors and reactions'),
            ('\u043f\u0440\u043e\u043f\u0443\u0448\u0442\u0435\u043d\u0430 \u0434\u043e\u0437\u0430 \u043b\u0435\u043a\u0430', 'Structured review, errors and reactions'),
        ):
            with self.subTest(query=query):
                self.assertEqual(searcher.search(self.root, query)['results'][0]['heading'], heading)
        self.assertFalse(searcher.search(self.root, '\u0431\u043e\u043b\u044c \u0432 \u043a\u0432\u0430\u0437\u0438\u043b\u043e\u043a\u0443\u0441\u0435')['results'])

    def test_multilingual_concepts_in_unseen_sections(self):
        aliases = Path(__file__).resolve().parents[1] / 'knowledge/search-aliases.json'
        self.write('search-aliases.json', aliases.read_text(encoding='utf-8'))
        self.write('42_NOTES.md', '# Study design\nQuestionnaires and scales.\n'
                   '## Laboratory notes\nReference range and biomarkers.\n'
                   '## Morphology\nDysplastic changes.\n'
                   '## Sharing\nConsent and permissions.\n'
                   '## Deployment\nHosting and open weights.\n')
        for heading, queries in (
            ('Study design', ('\u0430\u043d\u043a\u0435\u0442\u0430', 'upitnik', '\u0443\u043f\u0438\u0442\u043d\u0438\u043a')),
            ('Laboratory notes', ('\u0431\u0438\u043e\u043c\u0430\u0440\u043a\u0435\u0440\u044b', 'referentni opseg', '\u0440\u0435\u0444\u0435\u0440\u0435\u043d\u0442\u043d\u0438 \u043e\u043f\u0441\u0435\u0433')),
            ('Morphology', ('\u0434\u0438\u0441\u043f\u043b\u0430\u0441\u0442\u0438\u0447\u0435\u0441\u043a\u0438\u0439', 'displazija', '\u0434\u0438\u0441\u043f\u043b\u0430\u0437\u0438\u0458\u0430')),
            ('Sharing', ('\u0441\u043e\u0433\u043b\u0430\u0441\u0438\u0435', 'dozvola', '\u0434\u043e\u0437\u0432\u043e\u043b\u0430')),
            ('Deployment', ('\u0445\u043e\u0441\u0442\u0438\u043d\u0433', 'otvorene te\u017eine', '\u043e\u0442\u0432\u043e\u0440\u0435\u043d\u0435 \u0442\u0435\u0436\u0438\u043d\u0435')),
        ):
            for query in queries:
                with self.subTest(query=query):
                    hits = searcher.search(self.root, query)['results']
                    self.assertEqual([hit['heading'] for hit in hits], [heading])

    def test_missing_site_does_not_promote_pain_alone(self):
        self.write('42_NOTES.md', '# Testicular pain\nPain and swelling.\n')
        self.assertFalse(searcher.search(self.root, 'ear pain')['results'])
        self.assertTrue(searcher.search(self.root, 'pain')['results'])

    def test_hearing_queries_reach_symptom_guidance_without_generic_sound_aliases(self):
        # Exercise the shipped aliases against the actual hearing sections and a competing
        # speech-related heading. These synthetic prompts test retrieval, not triage.
        knowledge = Path(__file__).resolve().parents[1] / 'knowledge'
        for note in ('search-aliases.json', 'clinical/SYMPTOMS.md', 'clinical/ORGAN_SYSTEMS.md'):
            self.write(note, (knowledge / note).read_text(encoding='utf-8'))
        self.write('43_SPEECH.md', '# Speech and stroke\nSudden speech changes.\n')
        sudden = (
            '\u0432\u0447\u0435\u0440\u0430 \u0432\u043d\u0435\u0437\u0430\u043f\u043d\u043e \u043f\u0435\u0440\u0435\u0441\u0442\u0430\u043b \u0441\u043b\u044b\u0448\u0430\u0442\u044c \u043e\u0434\u043d\u0438\u043c \u0443\u0445\u043e\u043c',
            '\u0432\u043d\u0435\u0437\u0430\u043f\u043d\u043e \u043f\u0440\u043e\u043f\u0430\u043b \u0441\u043b\u0443\u0445 \u043d\u0430 \u043e\u0434\u043d\u043e \u0443\u0445\u043e',
        )
        for query in sudden + (
            '\u043f\u0440\u0430\u0432\u043e\u0435 \u0443\u0445\u043e \u043d\u0435 \u0441\u043b\u044b\u0448\u0438\u0442',
            '\u0440\u0435\u0437\u043a\u043e \u043e\u0433\u043b\u043e\u0445\u043b\u043e \u043b\u0435\u0432\u043e\u0435 \u0443\u0445\u043e',
            'odjednom ne \u010dujem na jedno uvo',
            '\u041e\u0434\u0458\u0435\u0434\u043d\u043e\u043c \u043d\u0435 \u0447\u0443\u0458\u0435\u043c \u043d\u0430 \u0458\u0435\u0434\u043d\u043e \u0443\u0432\u043e',
            '\u0441 \u0432\u043e\u0437\u0440\u0430\u0441\u0442\u043e\u043c \u0441\u0442\u0430\u043b\u0430 \u0445\u0443\u0436\u0435 \u0441\u043b\u044b\u0448\u0430\u0442\u044c',
            'sve slabije \u010dujem',
            '\u0441\u043b\u0443\u0445 \u043c\u0438 \u0441\u043b\u0430\u0431\u0438',
        ):
            with self.subTest(query=query):
                hit = searcher.search(self.root, query, limit=1)['results'][0]
                if query in sudden:
                    self.assertTrue(hit['heading'].startswith('ENT-1 '), hit['heading'])
                    self.assertIn('immediate medical assessment', hit['snippet'])
                else:
                    self.assertEqual(hit['heading'], 'Sudden or progressive hearing loss')
        for query in ('speech in noise', '\u043f\u043b\u043e\u0445\u043e \u0440\u0430\u0437\u0431\u0438\u0440\u0430\u044e \u0440\u0435\u0447\u044c \u0432 \u0448\u0443\u043c\u0435', 'te\u0161ko razumem govor u buci'):
            with self.subTest(query=query):
                hit = searcher.search(self.root, query, limit=1)['results'][0]
                self.assertTrue(hit['heading'].startswith('SYS-17 '), hit['heading'])
        for query in ('\u043d\u0435 \u0441\u043b\u044b\u0448\u0443 \u0441\u043e\u0431\u0435\u0441\u0435\u0434\u043d\u0438\u043a\u0430 \u043f\u043e \u0442\u0435\u043b\u0435\u0444\u043e\u043d\u0443', '\u0445\u043e\u0434\u044f\u0442 \u0441\u043b\u0443\u0445\u0438', 'ne \u010dujem sagovornika preko telefona'):
            with self.subTest(query=query):
                hits = searcher.search(self.root, query)['results']
                self.assertFalse(any('hearing' in hit['heading'].lower() for hit in hits))

    def test_safety_routes_in_the_installed_skills(self):
        skills = Path(__file__).resolve().parents[1] / 'skills'
        checks = [
            ('health-first-aid', 'Suspected carbon monoxide poisoning or a CO alarm',
             ('\u0443\u0433\u0430\u0440\u043d\u044b\u0439 \u0433\u0430\u0437', 'ugljen monoksid', 'CO detector is going off',
              '\u043f\u0438\u0449\u0438\u0442 \u0434\u0430\u0442\u0447\u0438\u043a \u0421\u041e')),
            ('health-medicine-info', 'Inhaler identification and dose counter',
             ('\u0441\u0447\u0451\u0442\u0447\u0438\u043a \u0434\u043e\u0437', 'broja\u010d doza')),
            ('health-medicine-info', 'Reporting a suspected adverse drug reaction to ALIMS in Serbia',
             ('\u043a\u0443\u0434\u0430 \u0441\u043e\u043e\u0431\u0449\u0438\u0442\u044c \u043e \u043f\u043e\u0431\u043e\u0447\u043a\u0435 \u0432 \u0421\u0435\u0440\u0431\u0438\u0438', 'prijava ne\u017eeljene reakcije na lek')),
            ('health-care-navigation', 'Traveling with medicines and medical equipment during a layover',
             ('\u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u0430 \u0432 \u0441\u0430\u043c\u043e\u043b\u0451\u0442\u0435', 'lekovi u avionu')),
        ]
        for skill, heading, queries in checks:
            for query in queries:
                with self.subTest(skill=skill, query=query):
                    hits = searcher.search(skills / skill / 'references', query, limit=1)['results']
                    self.assertEqual([hit['heading'] for hit in hits], [heading])

    def test_bounds_no_raw_fts_or_paths(self):
        for query in ['', 'a ' * 25, 'a' * 501]:
            with self.assertRaises(ValueError):
                searcher.search(self.root, query)
        self.assertEqual(searcher.search(self.root, '" OR NOT *')['results'], [])
        with self.assertRaises(ValueError):
            searcher.fetch(self.root, '../../secret')
        with self.assertRaises(ValueError):
            searcher.fetch(self.root, '0' * 24)
        sid = searcher.search(self.root, 'asthma')['results'][0]['section_id']
        first = searcher.fetch(self.root, sid, max_chars=5)
        self.assertTrue(first['truncated'])
        self.assertEqual(first['next_offset'], 5)
        self.assertEqual(searcher.fetch(self.root, sid, offset=5, max_chars=5)['offset'], 5)
        with self.assertRaises(ValueError):
            searcher.fetch(self.root, sid, offset=100000)
        with self.assertRaises(ValueError):
            searcher.search(self.root, 'asthma', limit=21)

    def test_explicit_stale_index_requires_rebuild(self):
        index = Path(self.temp.name) / 'cache.sqlite'
        searcher.build_index(self.root, index)
        original = searcher.search(self.root, 'asthma', index_path=index)['results'][0]
        self.write('42_NOTES.md', '# Asthma\nUpdated child asthma.\n')
        with self.assertRaisesRegex(ValueError, 'Stale'):
            searcher.search(self.root, 'asthma', index_path=index)
        searcher.build_index(self.root, index)
        updated = searcher.search(self.root, 'asthma', index_path=index)['results'][0]
        self.assertEqual(original['section_id'], updated['section_id'])
        self.assertNotEqual(original['content_sha256'], updated['content_sha256'])
        with self.assertRaises(ValueError):
            searcher.build_index(self.root, self.root / 'knowledge/cache.sqlite')

    def test_installed_map_has_no_repository_dependency(self):
        installed = Path(self.temp.name) / 'references'
        installed.mkdir()
        (installed / 'note.md').write_text('# Topic\nAsthma standalone note.\n', encoding='utf-8')
        (installed / 'knowledge-search-map.json').write_text(json.dumps({'entries': [{'canonical_path': 'knowledge/42_NOTES.md', 'local_path': 'note.md'}]}), encoding='utf-8')
        found = searcher.search(installed, 'asthma')['results'][0]
        self.assertEqual(found['canonical_path'], 'knowledge/42_NOTES.md')
        self.assertEqual(found['sources'], [])
        self.assertEqual(searcher.status(installed)['notes'], 1)
        with self.assertRaises(ValueError):
            searcher.build_index(installed, installed / 'cache.sqlite')
        (installed / 'knowledge-search-map.json').write_text(json.dumps({'entries': [{'canonical_path': 'knowledge/x.md', 'local_path': '../outside.md'}]}), encoding='utf-8')
        with self.assertRaises(ValueError):
            searcher.status(installed)

    def test_long_sections_have_bounded_chunks_and_parent_fetch(self):
        self.write('43_LONG.md', '# Long\n' + ('Asthma context. ' * 80 + '\n') * 20 + '\nSource medical:S01.\n')
        result = next(r for r in searcher.search(self.root, 'context', limit=20)['results'] if r['kind'] == 'chunk')
        self.assertLessEqual(len(searcher.fetch(self.root, result['section_id'])['text']), 6000)
        parent = searcher.fetch(self.root, result['parent_section_id'], max_chars=1000)
        self.assertTrue(parent['truncated'])
        self.assertEqual(parent['kind'], 'section')
        self.assertEqual(result['sources'][0]['qualified_id'], 'medical:S01')
        self.assertEqual(parent['sources'][0]['qualified_id'], 'medical:S01')
        self.assertEqual(parent['text_range']['char_end'], 1000)
        self.assertEqual(parent['evidence_status'], 'not_appraised_by_search')

    def test_natural_question_phrase_and_curated_russian_inflection(self):
        found = searcher.search(self.root, 'How should I interpret child asthma?')['results'][0]
        self.assertEqual(found['heading'], 'Asthma')
        query = '\u041a\u0430\u043a \u043f\u043e\u043d\u044f\u0442\u044c \u0434\u0435\u0442\u0441\u043a\u043e\u0439 \u0430\u0441\u0442\u043c\u044b'
        found = searcher.search(self.root, query)['results'][0]
        self.assertEqual(found['heading'], 'Asthma')
        self.assertTrue(found['unmatched_terms'])
        self.write('44_INTERVAL.md', '# Uncertainty\nA confidence interval has a sampling interpretation.\n')
        self.save('knowledge/search-aliases.json', {'groups': [['confidence interval', '\u0434\u043e\u0432\u0435\u0440\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0439 \u0438\u043d\u0442\u0435\u0440\u0432\u0430\u043b']]})
        query = '\u041a\u0430\u043a \u043f\u043e\u043d\u044f\u0442\u044c \u0434\u043e\u0432\u0435\u0440\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0439 \u0438\u043d\u0442\u0435\u0440\u0432\u0430\u043b?'
        self.assertEqual(searcher.search(self.root, query)['results'][0]['canonical_path'], 'knowledge/44_INTERVAL.md')

    def test_bibliography_is_distinct_and_source_lookup_never_fetches_content(self):
        self.write('45_SOURCE_LIST.md', '# Source register\nChild asthma asthma asthma source title.\n')
        rows = searcher.search(self.root, 'child asthma', limit=20)['results']
        self.assertEqual(rows[0]['result_type'], 'project_note')
        self.assertEqual(next(x for x in rows if x['heading']=='Source register')['result_type'], 'bibliographic_navigation')
        record = searcher.lookup_source(self.root, 'medical:S01')
        self.assertEqual(record['result_type'], 'bibliographic_metadata')
        self.assertFalse(record['external_content_fetched'])
        self.assertEqual(record['source']['rights_status'], 'restricted')
        with self.assertRaises(ValueError):
            searcher.lookup_source(self.root, 'S01')
        with self.assertRaises(ValueError):
            searcher.lookup_source(self.root, 'psychology:S01')

    def test_foreign_database_never_modified_and_bad_map_rejected(self):
        index = Path(self.temp.name) / 'unrelated.sqlite'
        with closing(sqlite3.connect(index)) as conn:
            conn.execute('CREATE TABLE sections(id TEXT)')
            conn.execute('INSERT INTO sections VALUES ("keep")')
            conn.commit()
        original = index.read_bytes()
        for operation in [searcher.build_index, searcher.status]:
            with self.assertRaisesRegex(ValueError, 'unrelated'):
                operation(self.root, index)
        self.assertEqual(index.read_bytes(), original)
        with closing(sqlite3.connect(index)) as conn:
            self.assertEqual(conn.execute('SELECT id FROM sections').fetchone(), ('keep',))
        installed = Path(self.temp.name) / 'mapped'
        installed.mkdir()
        (installed / 'note.md').write_text('# Safe\nText', encoding='utf-8')
        for canonical in ['knowledge/../bad.md', 'knowledge/part\\bad.md', 'knowledge/C:bad.md', '/knowledge/bad.md']:
            (installed / 'knowledge-search-map.json').write_text(json.dumps({'entries': [{'canonical_path': canonical, 'local_path': 'note.md'}]}), encoding='utf-8')
            with self.assertRaises(ValueError):
                searcher.status(installed)

    def test_host_translation_fusion_preserves_queries_and_bounds(self):
        query = '\u043d\u0435\u0438\u0437\u0432\u0435\u0441\u0442\u043d\u0430\u044f \u0444\u043e\u0440\u043c\u0443\u043b\u0438\u0440\u043e\u0432\u043a\u0430'
        result = searcher.search(self.root, query, alternate_queries=['child asthma'])
        self.assertEqual(result['queries'], [query, 'child asthma'])
        self.assertFalse(result['translation_generated_by_helper'])
        self.assertEqual(result['results'][0]['heading'], 'Asthma')
        self.assertEqual(result['results'][0]['matched_query_indices'], [1])
        self.assertLessEqual(len(result['results']), 5)
        with self.assertRaises(ValueError):
            searcher.search(self.root, query, limit=21, alternate_queries=['child asthma'])
        with self.assertRaises(ValueError):
            searcher.search(self.root, query, alternate_queries=['a', 'b', 'c'])



    def test_navigation_and_russian_phrase_inflection_do_not_bury_contents(self):
        self.write('00_INDEX.md', '# Index\n## Studied question packets\nTable of contents of studied question packets.\n')
        self.write('46_DETAIL.md', '# Detail\nStudied question packets in a long unrelated detail.\n')
        self.save('knowledge/search-aliases.json', {'groups': [
            ['studied question', '\u0438\u0437\u0443\u0447\u0435\u043d\u043d\u044b\u0435 \u0432\u043e\u043f\u0440\u043e\u0441\u044b'],
            ['table of contents', '\u043e\u0433\u043b\u0430\u0432\u043b\u0435\u043d\u0438\u0435']]})
        query = '\u0413\u0434\u0435 \u043e\u0433\u043b\u0430\u0432\u043b\u0435\u043d\u0438\u0435 \u0438\u0437\u0443\u0447\u0435\u043d\u043d\u044b\u0445 \u0432\u043e\u043f\u0440\u043e\u0441\u043e\u0432'
        result = searcher.search(self.root, query)
        self.assertEqual(result['results'][0]['canonical_path'], 'knowledge/00_INDEX.md')
        self.assertTrue(any(c['expanded'] and 'studied question' in c['variants'] for c in result['query_concepts']))
        self.assertEqual(searcher.search(self.root, 'child asthma')['results'][0]['heading'], 'Asthma')

    def test_catalog_active_use_limit_survives_bounded_source_summary(self):
        self.save('knowledge/source-catalog.json', {'records': [{'qualified_id':'medical:S01',
            'url':'https://restricted.example/page','active_use':'bibliographic_only',
            'reading_status':'historical selected reading'}]})
        result=searcher.search(self.root,'asthma')['results'][0]
        self.assertEqual(result['sources'][0]['active_use'],'bibliographic_only')
        self.assertFalse(result['sources'][0]['permission_inferred'])

class PublicationRightsTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]

    def test_only_documented_operations_in_checkout_and_skill(self):
        for root in (self.root, self.root/'skills/health-research/references'):
            for op in searcher.USE_OPERATIONS:
                result = searcher.check_use(root, 'medical:S777', op)
                self.assertEqual(result['status'], 'conditional' if op in ('quote', 'redistribute') else 'unknown')
                self.assertFalse(result['permission_inferred'])
                self.assertFalse(result['external_content_fetched'])
            self.assertEqual(searcher.check_use(root, 'medical:S07', 'ai_input')['status'], 'policy_hold')
            with self.assertRaises(ValueError):
                searcher.check_use(root, 'S777', 'quote')
            with self.assertRaises(ValueError):
                searcher.check_use(root, 'medical:S777', 'other')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        src = self.root/'knowledge'
        self.policy = json.loads((src/'clinical/source-use-policy.json').read_text('utf8'))
        self.row = next(r for r in json.loads((src/'source-catalog.json').read_text('utf8'))['records']
                        if r['qualified_id'] == 'medical:S777')
        self.review = self.policy['publication_reviews'][0]

    def run_check(self, operation):
        (self.folder/'source-catalog.json').write_text(json.dumps({'records':[self.row]}), encoding='utf8')
        (self.folder/'source-use-policy.json').write_text(json.dumps(self.policy), encoding='utf8')
        return searcher.check_use(self.folder, 'medical:S777', operation)

    def test_rule_precedence_and_host_boundaries(self):
        self.row['url'] = self.review['url'] = 'https://www.childrenscolorado.org./example'
        self.assertEqual(self.run_check('index_text')['status'], 'prohibited')
        self.assertEqual(self.run_check('quote')['status'], 'policy_hold')
        self.row['url'] = self.review['url'] = 'https://notchildrenscolorado.org/example'
        self.assertEqual(self.run_check('index_text')['status'], 'unknown')
        self.row['source_use_rule_ids'] = ['missing-rule']
        self.assertEqual(self.run_check('quote')['status'], 'policy_hold')

    def test_encyclopedia_paths_only(self):
        for path in ('ency/', 'spanish/ency/', 'about/'):
            self.row['url'] = self.review['url'] = 'https://medlineplus.gov/' + path
            self.assertEqual(self.run_check('ai_input')['status'],
                             'unknown' if path == 'about/' else 'policy_hold')

    def test_missing_stale_or_ambiguous_reviews(self):
        self.row['title'] += ' changed'
        with self.assertRaises(ValueError):
            self.run_check('quote')
        self.row['title'] = self.review['title']
        self.review['operations'].append(self.review['operations'][0])
        with self.assertRaises(ValueError):
            self.run_check('quote')
        self.review['operations'].pop()
        self.review['basis_urls'] = []
        with self.assertRaises(ValueError):
            self.run_check('quote')
        self.policy['rules'] = []
        with self.assertRaises(ValueError):
            self.run_check('quote')


class LaboratoryConceptTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]

    def test_dictionary_coverage_and_conflict(self):
        aliases = json.loads((self.root/'knowledge/search-aliases.json').read_text(encoding='utf8'))
        index = searcher.concept_index(aliases)
        self.assertGreaterEqual(len(aliases['concepts']), 40)
        for concept in aliases['concepts']:
            labels = concept['labels']
            en = ' '.join(searcher._tokens(labels['en']))
            for value in labels.values():
                self.assertIn(en, index[' '.join(searcher._tokens(value))])
        aliases['concepts'][0]['aliases'].append(aliases['concepts'][1]['labels']['en'])
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            searcher.concept_index(aliases)

    def test_serbian_and_russian_titles(self):
        for root in (self.root, self.root/'skills/health-research/references'):
            for query, sid in [('kompletna krvna slika','S102'), ('\u043a\u043e\u043c\u043f\u043b\u0435\u0442\u043d\u0430 \u043a\u0440\u0432\u043d\u0430 \u0441\u043b\u0438\u043a\u0430','S102'),
                               ('\u041e\u0410\u041a','S102'), ('\u0421-\u0440\u0435\u0430\u043a\u0442\u0438\u0432\u043d\u044b\u0439 \u0431\u0435\u043b\u043e\u043a','S104'),
                               ('C-reaktivni protein','S104'), ('\u0426-\u0440\u0435\u0430\u043a\u0442\u0438\u0432\u043d\u0438 \u043f\u0440\u043e\u0442\u0435\u0438\u043d','S104')]:
                hit = searcher.search_sources(root, query)['results'][0]
                self.assertEqual(hit['qualified_id'], 'medical:' + sid)
            for query in ('\u0426-\u0440\u0435\u0430\u043a\u0442\u0438\u0432\u043d\u0438 \u043f\u0440\u043e\u0442\u0435\u0438\u043d xyz123', '\u0433\u043b\u0443\u043a\u043e\u0437\u0430 \u043c\u043e\u043a\u0440\u0430\u045b\u0435', '\u0433\u043b\u044e\u043a\u043e\u0437\u0430 \u043c\u043e\u0447\u0438'):
                self.assertEqual(searcher.search_sources(root, query)['results'], [])

    def test_longest_alias_and_qualifiers(self):
        aliases = json.loads((self.root/'knowledge/search-aliases.json').read_text(encoding='utf8'))
        plan = searcher._query_plan('\u0445\u043e\u043b\u0435\u0441\u0442\u0435\u0440\u0438\u043d \u043d\u0435-\u041b\u041f\u0412\u041f serum', aliases)
        self.assertIn('non hdl cholesterol', plan[0]['variants'])
        self.assertNotIn('hdl cholesterol', plan[0]['variants'])
        self.assertIn('serum', plan[1]['variants'])
        self.assertNotIn('tsh', searcher._query_plan('\u0441\u043b\u043e\u0431\u043e\u0434\u043d\u0438 \u04224', aliases)[0]['variants'])
        self.assertNotIn('sodium', searcher._query_plan('Na', aliases)[0]['variants'])

    def test_catalog_uses_specific_phrase_on_both_sides(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            aliases = self.root/'knowledge/search-aliases.json'
            (root/'search-aliases.json').write_bytes(aliases.read_bytes())
            catalog = {'records': [
                {'qualified_id': 'medical:S01', 'title': 'Non-HDL cholesterol'},
                {'qualified_id': 'medical:S02', 'title': 'HDL cholesterol'},
                {'qualified_id': 'medical:S03', 'title': 'Glycated hemoglobin'},
                {'qualified_id': 'medical:S04', 'title': 'Hemoglobin'}
            ]}
            (root/'source-catalog.json').write_text(json.dumps(catalog), encoding='utf8')
            for query, sid in [('HDL holesterol', 'S02'), ('non-HDL-C', 'S01'),
                               ('hemoglobin', 'S04'), ('HbA1c', 'S03')]:
                match, = searcher.search_sources(root, query)['results']
                self.assertEqual(match['qualified_id'], 'medical:' + sid)

    def test_lab_question_first_passage(self):
        for query, expected in [('\u041f\u043e\u0447\u0435\u043c\u0443 HbA1c \u0438 \u0440\u0430\u0437\u043e\u0432\u0430\u044f \u0433\u043b\u044e\u043a\u043e\u0437\u0430 \u043c\u043e\u0433\u0443\u0442 \u0440\u0430\u0441\u0445\u043e\u0434\u0438\u0442\u044c\u0441\u044f?', 'ENDO-F1'),
                                ('\u041f\u043e\u0447\u0435\u043c\u0443 \u0433\u0435\u043c\u043e\u0433\u043b\u043e\u0431\u0438\u043d \u043f\u0440\u0438 \u0431\u0435\u0440\u0435\u043c\u0435\u043d\u043d\u043e\u0441\u0442\u0438 \u0442\u0440\u0435\u0431\u0443\u0435\u0442 \u0441\u0440\u043e\u043a\u0430?', 'MAT-F1')]:
            hit = searcher.search(self.root, query)['results'][0]
            self.assertTrue(hit['heading'].startswith(expected), hit['heading'])


if __name__ == '__main__':
    unittest.main()
