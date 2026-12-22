"""Inventory canonical sections and recorded claim links without copying note bodies."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from knowledge_search import _hash, _inputs, _sections, claim_links


ROOT = Path(__file__).resolve().parents[1]
SOURCE = re.compile(r'(?<![\w:])(?:(medical|psychology):)?(S\d+)(?!\w)')


def inventory(root):
    navigation = json.loads((root / 'knowledge/clinical/navigation.json').read_text(encoding='utf-8'))
    topics = navigation['topics']
    links = claim_links(root, include_numbered=True)['links']
    catalog = json.loads((root / 'knowledge/source-catalog.json').read_text(encoding='utf-8'))
    known_ids = {record['qualified_id'] for record in catalog['records']}
    module_topics = defaultdict(set)
    for topic in topics:
        module_topics[topic['module']].add(topic['id'])
    reverse_mentions = defaultdict(list)
    review_queue = []
    topic_links = defaultdict(set)
    section_links = defaultdict(set)
    legacy_links = defaultdict(set)
    for link in links:
        for topic in link.get('topic_ids', []):
            topic_links[topic].add(link['claim_id'])
        record = link.get('record') or {}
        if link.get('status') != 'locator_recorded':
            continue
        if link.get('module') and record.get('section_sha256'):
            key = ('knowledge/' + link['module'], record['section_sha256'])
            section_links[key].add(link['claim_id'])
        elif (link.get('note_section') or '').startswith('longevity/'):
            module, heading = link['note_section'].split(' / ', 1)
            legacy_links['knowledge/' + module].add((heading, link['claim_id']))

    modules = {}
    for canonical, body in _inputs(root)[1]:
        if canonical.startswith('knowledge/psychology/'):
            continue
        sections = []
        for section in _sections(canonical, body):
            if section['kind'] != 'section':
                continue
            mentions = []
            for offset, line in enumerate(section['text'].splitlines(keepends=True)):
                ids = sorted({f'{namespace or "medical"}:{sid}'
                              for namespace, sid in SOURCE.findall(re.sub(r'https?://\S+', '', line))})
                if ids:
                    mentions.append({
                        'line': section['line_start'] + offset,
                        'sha256': _hash(line),
                        'source_ids': ids,
                        'unknown_source_ids': sorted(set(ids) - known_ids),
                        'status': 'lexical_mentions_unverified',
                    })
            claim_ids = sorted(section_links[(canonical, section['content_sha256'])])
            for heading, claim_id in legacy_links[canonical]:
                if section['heading'] == heading or section['heading'].startswith(heading + ' '):
                    claim_ids.append(claim_id)
            claim_ids = sorted(set(claim_ids))
            locator = {
                'canonical_module': canonical,
                'section_id': section['section_id'],
                'content_sha256': section['content_sha256'],
                'topic_ids': sorted(module_topics[canonical]),
            }
            for mention in mentions:
                for source_id in mention['source_ids']:
                    reverse_mentions[source_id].append({
                        **locator,
                        'line': mention['line'],
                        'line_sha256': mention['sha256'],
                        'status': 'lexical_mentions_unverified',
                        'known_source_id': source_id in known_ids,
                    })
            if not mentions:
                review_queue.append({
                    **locator,
                    'line_start': section['line_start'],
                    'line_end': section['line_end'],
                    'recorded_claim_ids': claim_ids,
                    'status': 'no_inline_source_id_candidate',
                    'evidence_status': 'unassessed',
                })
            sections.append({
                **{key: section[key] for key in (
                    'section_id', 'heading_path', 'line_start', 'line_end', 'content_sha256')},
                'source_mentions': mentions,
                'recorded_claim_ids': claim_ids,
                'claim_mapping_status': ('selected_claims_recorded' if claim_ids
                                         else 'individual_claim_mapping_unassessed'),
            })
        modules[canonical] = sections

    topic_rows = []
    for topic in topics:
        module = topic['module']
        topic_rows.append({
            'topic_id': topic['id'],
            'canonical_module': module,
            'navigation_source_ids': ['medical:' + sid for sid in topic['source_ids']],
            'bibliographic_source_ids': ['medical:' + sid for sid in topic.get('bibliographic_source_ids', [])],
            'route_ids': topic['route_ids'],
            'recorded_topic_claim_ids': sorted(topic_links[topic['id']]),
            'sections': modules[module],
        })
    topic_modules = {topic['module'] for topic in topics}
    return {
        'schema': 'clinical-coverage-inventory-v1',
        'scope': 'Canonical public medical notes; selected claim links only. Section inventory is not medical appraisal.',
        'topic_count': len(topic_rows),
        'claim_link_statuses': {link['claim_id']: link['status'] for link in links},
        'reverse_source_mentions': dict(sorted(reverse_mentions.items())),
        'review_queue': review_queue,
        'topics': topic_rows,
        'other_canonical_medical_notes': [
            {'canonical_module': path, 'sections': sections}
            for path, sections in sorted(modules.items())
            if path not in topic_modules
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Write inventory to the requested file; defaults to stdout')
    args = parser.parse_args()
    rendered = json.dumps(inventory(ROOT), ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(rendered, encoding='utf-8', newline='\n')
    else:
        print(rendered, end='')


if __name__ == '__main__':
    main()
