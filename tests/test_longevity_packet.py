"""Source/measure and installed-retrieval checks; not clinical validation."""
import json
import math
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LongevityPacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads((ROOT/'knowledge/longevity/statistics.json').read_text(encoding='utf-8'))
        cls.ledger = json.loads((ROOT/'knowledge/longevity/evidence-ledger.json').read_text(encoding='utf-8'))

    def test_every_statistical_source_has_reading_and_rights_provenance(self):
        known = {r['source_id']: r for r in self.ledger['records']}
        records = self.stats['prevention_panels'] + self.stats['geroscience_records'] + [self.stats['mouse_denominator_example']]
        canonical = {'medical:'+r['id'] for r in json.loads((ROOT/'knowledge/sources.json').read_text(encoding='utf-8'))}
        for record in records:
            with self.subTest(source=record['source_id']):
                self.assertIn(record['source_id'], known)
                self.assertIn(record['source_id'], canonical)
                source = known[record['source_id']]
                self.assertTrue(source['reading_scope'])
                self.assertTrue(source['rights'])
                self.assertLessEqual(source['checked_on'], self.stats['checked_on'])

    def test_intervals_are_ordered_and_not_mislabeled_iqr(self):
        def inspect(value):
            if isinstance(value, dict):
                if all(k in value for k in ['estimate','lower','upper']):
                    self.assertLessEqual(value['lower'], value['estimate'])
                    self.assertLessEqual(value['estimate'], value['upper'])
                ci=value.get('confidence_interval')
                if ci and value.get('estimate') is not None:
                    self.assertLessEqual(ci['lower'],value['estimate'])
                    self.assertLessEqual(value['estimate'],ci['upper'])
                if 'interquartile_range' in value:
                    self.assertNotIn('confidence_interval',value)
                for item in value.values(): inspect(item)
            elif isinstance(value,list):
                for item in value: inspect(item)
        inspect(self.stats)

    def test_mouse_remaining_survival_does_not_become_total_or_human(self):
        row=self.stats['mouse_denominator_example']
        remaining=row['reported_median_remaining_lifespan_weeks']
        total=row['derived_median_total_age_weeks']
        for group,value in remaining.items():
            self.assertAlmostEqual(total[group],row['treatment_start_age_weeks']+value)
        remaining_gain=(remaining['aav_osk_doxycycline']/remaining['control_doxycycline']-1)*100
        total_gain=(total['aav_osk_doxycycline']/total['control_doxycycline']-1)*100
        self.assertGreater(remaining_gain,100)
        self.assertLess(total_gain,10)
        self.assertTrue(row['not_human_data'])

    def test_adverse_events_and_affected_people_are_distinct(self):
        record=next(r for r in self.stats['geroscience_records'] if r['endpoint']=='Adverse-event count')
        counts=record['absolute']
        self.assertGreater(counts['active_event_count'],counts['active_participants_with_event'])
        self.assertEqual(counts['active_participants_with_event'],counts['placebo_participants_with_event'])
        self.assertLess(record['confidence_interval']['lower'],1)
        self.assertGreater(record['confidence_interval']['upper'],1)

    def test_absolute_percentage_points_keep_their_units_and_horizon(self):
        record=next(r for r in self.stats['prevention_panels'] if r['id']=='statin_primary_prevention_mortality')
        self.assertEqual(record['absolute_effect']['unit'],'percentage_points')
        self.assertAlmostEqual(record['absolute_effect']['estimate']*10,-3.5)
        self.assertIn('Varying',record['follow_up'])
        self.assertIn('1 to 6 years',record['follow_up'])
        self.assertIn('no fixed-year NNT',record['caution'])

    def test_relevant_installed_skills_have_complete_nested_packet(self):
        for skill in ['health-explain','health-prevention','health-research','health-contribute','health-nutrition']:
            refs=ROOT/'skills'/skill/'references'
            mapping=json.loads((refs/'knowledge-search-map.json').read_text(encoding='utf-8'))
            paths={r['canonical_path']:r['local_path'] for r in mapping['entries']}
            for name in ['00_READING_PLAN.md','10_PREVENTION_EVIDENCE.md','20_GEROSCIENCE_EVIDENCE.md','30_RADICAL_EXTENSION_EVIDENCE.md','40_STATISTICS_GUIDE.md']:
                canonical='knowledge/longevity/'+name
                self.assertEqual(paths[canonical],'longevity/'+name)
                self.assertEqual((refs/paths[canonical]).read_bytes(),(ROOT/canonical).read_bytes())
            self.assertTrue((refs/'longevity/statistics.json').is_file())

    def test_qualified_source_links_and_locators(self):
        script = ROOT / 'skills/health-prevention/scripts/knowledge_search.py'
        def lookup(sid):
            output = subprocess.check_output([sys.executable, str(script), 'source', sid, '--claims'])
            return json.loads(output)['claims']['links']
        activity = lookup('medical:S769')
        self.assertEqual(len(activity), 3)
        self.assertEqual(len({row['claim_id'] for row in activity}), 3)
        self.assertTrue(all('Table 2' in row['source_location'] and
                            row['record']['caution'] and not row['permission_inferred'] for row in activity))
        diet = lookup('medical:S774')
        self.assertEqual(len(diet), 2)
        self.assertTrue(all(r['location_check'] == 'pinned' and 'Table 3' in r['source_location'] for r in diet))
        review = lookup('medical:S772')
        self.assertEqual(review, lookup('medical:S773'))
        self.assertEqual(review[0]['record']['n'], 85186)
        self.assertEqual(review[0]['disagreements'][0]['reported_value'], 85816)
        self.assertEqual(review[0]['disagreements'][0]['field'], 'n')
        self.assertIn('medicines', review[0]['topic_ids'])
        primary, subgroup = lookup('medical:S777')
        self.assertTrue(all(r['location_check'] == 'pinned' and '20_GEROSCIENCE' in r['note_section']
                            and not r['permission_inferred'] for r in (primary, subgroup)))
        self.assertIn('visceral adiposity', primary['source_location'])
        self.assertIn('Table 2, females at 48 weeks', subgroup['source_location'])
        self.assertIn('not kilograms', subgroup['record']['unit'])
        self.assertIn('Table 3, All cause', lookup('medical:S779')[0]['source_location'])
        self.assertIn('Figure 3a', lookup('medical:S781')[0]['source_location'])
        for number in (778, 780, 782, 677):
            for row in lookup('medical:S' + str(number)):
                self.assertEqual(row['location_basis']['kind'], 'indexed_primary_excerpt')
                self.assertTrue(row['location_basis']['limits'])
        plan, = lookup('medical:S780')
        self.assertEqual(plan['relation'], 'describes_plan')
        self.assertIsNone(plan['record']['estimate'])
        mouse, = lookup('medical:S785')
        self.assertIn('30_RADICAL_EXTENSION_EVIDENCE.md / R1.', mouse['note_section'])
        self.assertEqual(mouse['relation'], 'reports_inputs_for_derivation')
        self.assertTrue(mouse['record']['not_human_data'])
        self.assertEqual(lookup('psychology:S01'), [])

    def test_topic_and_claim_selectors_agree_in_checkout_and_installed_packet(self):
        def trace(folder, *args):
            output = subprocess.check_output([sys.executable, str(folder / 'scripts/knowledge_search.py'),
                                              'claims', *args])
            return json.loads(output)
        topic = trace(ROOT, '--topic', 'medicines')
        direct = trace(ROOT, '--id', 'prevention.statin_primary_prevention_mortality')
        self.assertEqual(len(direct['links']), 1)
        self.assertIn(direct['links'][0], topic['links'])
        self.assertEqual(topic, trace(ROOT / 'skills/health-explain', '--topic', 'medicines'))
        self.assertEqual(trace(ROOT, '--id', 'synthetic-unknown')['links'], [])
        self.assertEqual(trace(ROOT / 'skills/health-family-care', '--topic', 'nutrition')['scope'],
                         'clinical/claim-review.json')

    def test_complete_and_consistent_packet(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        self.addCleanup(sys.path.pop, 0)
        from knowledge_search import claim_links
        links = claim_links(ROOT)['links']
        statistical = [r for r in links if 'module' not in r]
        self.assertEqual(len({r['claim_id'] for r in statistical}), 30)
        self.assertTrue(all(r['location_check'] == 'pinned' and r['topic_ids'] and r['source_location']
                            and r['record'] is not None for r in statistical))
        for skill in ('health-explain', 'health-prevention', 'health-research', 'health-contribute', 'health-nutrition'):
            self.assertEqual(links, claim_links(ROOT / 'skills' / skill / 'references')['links'])

    def test_changed_comparison_and_policy_hold(self):
        import tempfile
        import shutil
        sys.path.insert(0, str(ROOT / 'scripts'))
        self.addCleanup(sys.path.pop, 0)
        from validate import validate_claims
        from knowledge_search import claim_links
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'knowledge/longevity', root / 'knowledge/longevity')
            shutil.copyfile(ROOT / 'knowledge/source-catalog.json', root / 'knowledge/source-catalog.json')
            (root / 'knowledge/clinical').mkdir()
            for name in ('navigation.json', 'source-use-policy.json'):
                rel = Path('knowledge/clinical') / name
                shutil.copyfile(ROOT / rel, root / rel)
            validate_claims(root)
            packet = root / 'knowledge/longevity'
            note = packet / '30_RADICAL_EXTENSION_EVIDENCE.md'
            note.write_text(note.read_text(encoding='utf-8').replace('8.86', '8.87'), encoding='utf-8')
            mouse, = claim_links(root, 'medical:S785')['links']
            self.assertEqual(mouse['status'], 'review_stale')
            self.assertIsNone(mouse['record'])
            shutil.copyfile(ROOT / 'knowledge/longevity' / note.name, note)
            note = packet / '20_GEROSCIENCE_EVIDENCE.md'
            note.write_text(note.read_text(encoding='utf-8').replace('PEARL:', 'PEARL synthetic:'), encoding='utf-8')
            rows = claim_links(root, 'medical:S777')['links']
            self.assertTrue(all(r['status'] == 'review_stale' and r['record'] is None for r in rows))
            shutil.copyfile(ROOT / 'knowledge/longevity' / note.name, note)
            manifest = packet / 'claim-review.json'
            review = json.loads(manifest.read_bytes())
            review['reviews'] = [p for p in review['reviews'] if p['source_id'] != 'medical:S777']
            manifest.write_text(json.dumps(review), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'geroscience review'):
                claim_links(root)
            shutil.copyfile(ROOT / 'knowledge/longevity' / manifest.name, manifest)
            original = claim_links(root, 'medical:S767')
            policy_path = root / 'knowledge/clinical/source-use-policy.json'
            raw_policy = policy_path.read_bytes()
            policy = json.loads(raw_policy)
            policy['rules'].append({'id': 'synthetic-hold', 'host_suffix': 'jamanetwork.com',
                                    'path_prefix': '/', 'action': 'exclude'})
            policy_path.write_text(json.dumps(policy), encoding='utf-8')
            restricted = claim_links(root, 'medical:S767')
            self.assertNotEqual(original['claims_fingerprint'], restricted['claims_fingerprint'])
            self.assertTrue(all(row['status'] == 'policy_hold' and row['record'] is None
                                for row in restricted['links']))
            policy['rules'].append({'id': 'synthetic-location-hold', 'host_suffix': 'oncotarget.com',
                                    'path_prefix': '/', 'action': 'exclude'})
            policy_path.write_text(json.dumps(policy), encoding='utf-8')
            safety, = claim_links(root, 'medical:S784')['links']
            self.assertEqual(safety['status'], 'policy_hold')
            self.assertIsNone(safety['record'])
            policy_path.unlink()
            self.assertTrue(all(r['status'] == 'policy_hold' for r in claim_links(root)['links']))
            policy_path.write_bytes(raw_policy)
            stats = root / 'knowledge/longevity/statistics.json'
            data = json.loads(stats.read_text(encoding='utf-8'))
            data['prevention_panels'][0]['reference'] = 'synthetic_changed_comparator'
            stats.write_text(json.dumps(data), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Review changed claim links'):
                validate_claims(root)
            changed = claim_links(root, 'medical:S767')
            self.assertTrue(all(row['status'] == 'review_stale' and row['record'] is None for row in changed['links']))
            self.assertNotEqual(original['claims_fingerprint'], changed['claims_fingerprint'])
            catalog = json.loads((root / 'knowledge/source-catalog.json').read_text(encoding='utf-8'))
            next(r for r in catalog['records'] if r['qualified_id'] == 'medical:S767')['active_use'] = 'bibliographic_only'
            rows = claim_links(root, 'medical:S767', catalog)['links']
            self.assertEqual(len(rows), 5)
            self.assertTrue(all(r['status'] == 'policy_hold' and r['record'] is None for r in rows))

    def test_installed_search_retrieves_drug_and_cessation_cards(self):
        skill=ROOT/'skills/health-prevention'
        queries=[('rapamycin RAPA', '20_GEROSCIENCE_EVIDENCE.md'),
                 ('\u043e\u0442\u043a\u0430\u0437 \u043e\u0442 \u043a\u0443\u0440\u0435\u043d\u0438\u044f', '10_PREVENTION_EVIDENCE.md')]
        for query,expected in queries:
            completed=subprocess.run([sys.executable,'-X','utf8',str(skill/'scripts/knowledge_search.py'),
                '--root',str(skill/'references'),'search',query,'--limit','5'],check=True,capture_output=True,text=True,encoding='utf-8')
            result=json.loads(completed.stdout)
            self.assertIn(expected,json.dumps(result))

    def test_clinical_claim_bidirectional_and_holds(self):
        import tempfile
        import shutil
        sys.path.insert(0, str(ROOT / 'scripts'))
        self.addCleanup(sys.path.pop, 0)
        from knowledge_search import clinical_claim_links, clinical_digest, fetch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'knowledge/clinical', root / 'clinical')
            shutil.copyfile(ROOT / 'knowledge/source-catalog.json', root / 'source-catalog.json')
            manifest_path = root / 'clinical/claim-review.json'
            manifest = json.loads(manifest_path.read_bytes())
            claim = manifest['claims'][0]
            key = claim['claim_id']
            def lookup():
                return clinical_claim_links(root, claim_id=key)['links'][0]
            original = lookup()
            self.assertEqual(original['status'], 'locator_recorded')
            self.assertEqual(original['focused_text'], original['passage'][claim['focus_start']:claim['focus_end']])
            fetched = fetch(ROOT, original['section_id'], index_path=root / 'fetch.sqlite',
                            expected_sha256=original['section_sha256'])
            self.assertIn(original['passage'], fetched['text'])
            for source in original['sources']:
                self.assertEqual(source['focused_text'], original['passage'][source['focus_start']:source['focus_end']])
            self.assertIn(original, clinical_claim_links(root, topic=claim['topic_ids'][0])['links'])
            for source in claim['sources']:
                self.assertIn(original, clinical_claim_links(root, source['source_id'])['links'])
            self.assertFalse(clinical_claim_links(root, claim_id='synthetic-missing')['links'])
            note = root / 'clinical' / claim['module']
            content = note.read_text(encoding='utf-8')
            note.write_text(content.replace(original['passage'], 'synthetic changed passage', 1), encoding='utf-8')
            self.assertEqual(lookup()['status'], 'review_stale')
            self.assertIsNone(lookup()['passage'])
            note.write_text(content, encoding='utf-8')
            previous_end = claim['focus_end']
            claim['focus_end'] = len(original['passage']) + 1
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            self.assertEqual(lookup()['status'], 'review_stale')
            claim['focus_end'] = previous_end
            claim['sources'][0]['relation'] = 'conflicts'
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            self.assertEqual(lookup()['status'], 'review_stale')
            claim['review_sha256'] = clinical_digest({k:v for k,v in claim.items() if k != 'review_sha256'})
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            self.assertEqual(lookup()['status'], 'conflict_hold')
            self.assertTrue(lookup()['has_disagreement'])
            self.assertIsNone(lookup()['passage'])
            claim['sources'][0]['review_hold'] = 'policy_hold'
            claim['sources'][0]['terms_url'] = 'https://example.invalid/terms'
            claim['sources'][0]['terms_checked_on'] = '2026-12-21'
            claim['sources'][0]['hold_reason'] = 'Synthetic unknown permission'
            claim['review_sha256'] = clinical_digest({k:v for k,v in claim.items() if k != 'review_sha256'})
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            self.assertEqual(lookup()['status'], 'policy_hold')
            self.assertTrue(lookup()['reviewed_policy_holds'])
            self.assertIsNone(lookup()['focused_text'])
            policy_path = root / 'clinical/source-use-policy.json'
            policy = json.loads(policy_path.read_bytes())
            from urllib.parse import urlparse
            policy['rules'].append({'id': 'synthetic-hold', 'host_suffix': urlparse(claim['sources'][0]['url']).hostname,
                                    'action': 'exclude'})
            policy_path.write_text(json.dumps(policy), encoding='utf-8')
            self.assertEqual(lookup()['status'], 'policy_hold')
            self.assertFalse(lookup()['sources'])
            self.assertTrue(lookup()['review_stale'])
            self.assertFalse(lookup()['reviewed_policy_holds'])

    def test_no_provisional_keys_or_private_project_links_in_packet(self):
        for path in (ROOT/'knowledge/longevity').glob('*'):
            if path.is_file():
                text=path.read_text(encoding='utf-8')
                self.assertIsNone(re.search(r'L-(?:G|R|T|A|C|D|AL|S)\d{2}',text),str(path))
                self.assertNotIn('drive.google.com',text)
                self.assertNotIn('docs.google.com',text)


if __name__=='__main__':
    unittest.main()
