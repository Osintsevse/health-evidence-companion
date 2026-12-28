"""Compare both retrieval modes with the reviewed baseline and run visible probes."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import knowledge_search

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'evals/knowledge-search-baseline.json'


def compare(reference, current):
    failures = []
    if current['overall']['errors']:
        failures.append('retrieval error')
    for dimension in ('language', 'category'):
        for name, old in reference[dimension].items():
            new = current['by'][dimension][name]
            print(dimension, name, 'baseline', old, 'current', new)
            for key in ('cases', 'scored_cases', 'excluded_cases'):
                if old[key] != new[key]:
                    failures.append(f'{dimension}/{name}: changed {key}')
            for key, floor in old['metrics'].items():
                if floor is not None and (new['metrics'][key] is None or new['metrics'][key] < floor):
                    failures.append(f'{dimension}/{name}: {key} below {floor}')
    return failures


def probes(index):
    symptoms = 'knowledge/clinical/SYMPTOMS.md'
    medicines = 'knowledge/clinical/MEDICINES.md'
    # Visible synthetic regressions, separate from the original 200 authored cases.
    cases = [
        ('ru', '\u043f\u0440\u043e\u043f\u0443\u0441\u0442\u0438\u043b\u0430 \u0434\u043e\u0437\u0443 \u043b\u0435\u043a\u0430\u0440\u0441\u0442\u0432\u0430', 'missed medication dose', medicines, 'Structured review, errors and reactions'),
        ('sr', 'propustio sam dozu leka', 'missed medication dose', medicines, 'Structured review, errors and reactions'),
        ('ru', '\u0441\u043e\u0433\u043b\u0430\u0441\u0438\u0435 \u043d\u0430 \u043e\u0431\u0440\u0430\u0431\u043e\u0442\u043a\u0443 \u0434\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u0430', 'document processing consent', 'knowledge/20_PRIVATE_DOCUMENT_IMPORT_AND_HISTORY.md', 'Destination, identity and authorization'),
        ('sr', 'pristanak na obradu dokumenata', 'document processing consent', 'knowledge/20_PRIVATE_DOCUMENT_IMPORT_AND_HISTORY.md', 'Destination, identity and authorization'),
        ('ru', '\u0431\u043e\u043b\u044c \u0432 \u0443\u0445\u0435', 'ear pain', symptoms, 'Ear pain and discharge'),
        ('sr', 'bol u uhu', 'ear pain', symptoms, 'Ear pain and discharge'),
        ('sr', 'gu\u0161enje bol u grudima', 'shortness of breath chest pain', symptoms, 'Chest pain or pressure'),
        ('sr', '\u0433\u0443\u0448\u0435\u045a\u0435 \u0431\u043e\u043b \u0443 \u0433\u0440\u0443\u0434\u0438\u043c\u0430', 'shortness of breath chest pain', symptoms, 'Chest pain or pressure'),
        ('sr', 'propu\u0161tena doza leka', 'missed medicine dose', medicines, 'Structured review, errors and reactions'),
        ('sr', '\u043f\u0440\u043e\u043f\u0443\u0448\u0442\u0435\u043d\u0430 \u0434\u043e\u0437\u0430 \u043b\u0435\u043a\u0430', 'missed medicine dose', medicines, 'Structured review, errors and reactions'),
        ('sr', 'Govori normalno, ali mu je odjednom oslabila desna ruka', 'sudden weak right arm normal speech', 'knowledge/clinical/EMERGENCY.md', 'Suspected stroke or transient ischaemic attack'),
        ('ru', '\u0423 \u043c\u0435\u043d\u044f \u0434\u0430\u0432\u043d\u043e \u0432\u0437\u0434\u0443\u0442\u0438\u0435 \u043f\u043e\u0441\u043b\u0435 \u0435\u0434\u044b, \u0441\u0438\u043b\u044c\u043d\u043e\u0439 \u0431\u043e\u043b\u0438 \u0432 \u0436\u0438\u0432\u043e\u0442\u0435 \u043d\u0435\u0442', 'bloating meal', 'knowledge/60_DIGESTION_AND_FOOD_TOLERANCE.md', 'When a meal seems to trigger bloating'),
        ('sr', 'Nemam bol u stomaku. Da li su Ozempic i Wegovy zamenljivi?', 'Ozempic Wegovy indications', medicines, 'Semaglutide for weight management: Ozempic, Wegovy and appetite'),
        ('ru', '\u041e\u0437\u0435\u043c\u043f\u0438\u043a \u043f\u0440\u043e\u043f\u0443\u0441\u0442\u0438\u043b \u0434\u043e\u0437\u0443', 'Ozempic missed dose', medicines, 'Ozempic and Zepbound: possible overdose or missed dose'),
        ('ru', '\u043c\u043b\u0430\u0434\u0435\u043d\u0435\u0446 \u043f\u043b\u043e\u0445\u043e \u0435\u0441\u0442 \u043c\u0435\u043d\u044c\u0448\u0435 \u043c\u043e\u043a\u0440\u044b\u0445 \u043f\u043e\u0434\u0433\u0443\u0437\u043d\u0438\u043a\u043e\u0432', 'infant poor feeding reduced urine', 'knowledge/clinical/PEDIATRICS.md', 'Newborn and young-infant illness: lower threshold, even without fever'),
    ]
    failures = []
    for language, query, alternate, path, heading in cases:
        for mode, extra in [('native', None), ('alternate', [alternate])]:
            hits = knowledge_search.search(ROOT, query, index_path=index, limit=5, alternate_queries=extra)['results']
            rank = next((i for i, hit in enumerate(hits, 1)
                         if (hit['canonical_path'], hit['heading']) == (path, heading)), None)
            print(language, mode, ascii(query), 'rank@5', rank)
            if rank is None:
                failures.append(f'{language}/{mode}/{ascii(query)} missed {heading}')
    return failures


def main(paths):
    baseline = json.loads(BASELINE.read_text(encoding='utf-8'))
    failures = []
    fingerprints = set()
    print('Reference', baseline['commit'], baseline['corpus_fingerprint'])
    for mode, path in zip(('native_query_only', 'host_authored_alternates'), paths, strict=True):
        result = json.loads(Path(path).read_text(encoding='utf-8'))
        print(mode, result['corpus_fingerprint'], result['overall'])
        fingerprints.add(result['corpus_fingerprint'])
        if result['query_mode'] != mode or result['cases_sha256'] != baseline['cases_sha256']:
            raise ValueError('Unexpected mode or changed fixture. Review labels before rebaselining.')
        failures.extend(compare(baseline[mode], result))
    with TemporaryDirectory() as folder:
        index = Path(folder) / 'search.db'
        if fingerprints != {knowledge_search.build_index(ROOT, index)['fingerprint']}:
            raise ValueError('Both reports must use the current corpus')
        failures.extend(probes(index))
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    main(sys.argv[1:])
