"""Local packaging/content checks. This is not medical or platform certification."""
import csv
import datetime
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

from sync_references import MAP, SEARCH_SKILLS, destination, expected

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = {'.codex-plugin/plugin.json', '.claude-plugin/plugin.json', 'plugin.json', 'LICENSE', 'NOTICE.md', 'PRIVACY.md', 'TERMS.md'}
TEXT_SUFFIXES = {'.md', '.json', '.csv', '.py', '.yaml', '.yml', '.svg', '.txt', '.html', '.mjs', '.css'}
SKIP_DIRS = {'.git', 'dist', '__pycache__', '.venv', 'worktrees'}
SOURCE_MANIFEST = Path('scripts/source-files.txt')
# Both stored and expanded size stay bounded despite per-skill reference copies.
MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
# Only reviewed, entirely blank Markdown forms may be distributed. A layout
# change requires reviewing the new blank form and updating its digest here.
BLANK_MARKDOWN_SHA256 = {
    'patient_card.template.md': '86b3ebbb738771728466ee92c4c9d424d335464d0b6b4865dcfd2dc918c1ee41',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def privacy_check(text, path):
    # Deliberately heuristic. Never print matched secrets/content in errors.
    patterns = [r'https?://(?:drive\.google\.com|docs\.google\.com)/',
                r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})',
                r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
                r'\bsk-[A-Za-z0-9]{32,}\b', r'sediment://file_[A-Za-z0-9]+']
    require(not any(re.search(p, text) for p in patterns), f'Potential private link or secret in {path}')
    require(not re.search('[\u0400-\u04ff]', text), f'Non-English source content in {path}')


def check_blank(template, path):
    require(template.get('is_blank_template') is True, f'Filled/unmarked template: {path}')
    allowed = {
        'format': 'personal_health_archive', 'schema_version': '1.0',
        'privacy': 'filled_copy_must_be_outside_general_knowledge',
        'reconciliation_status': 'unknown', 'information_status': 'unknown',
        'event_date_precision': 'unknown', 'prescription_status': 'unknown',
        'actual_use_status': 'unknown', 'verification_status': 'unknown',
    }

    def visit(value, key=None):
        if isinstance(value, dict):
            for k, v in value.items():
                visit(v, k)
        elif isinstance(value, list):
            require(value == [], f'Nonempty template list: {path}')
        elif key == 'is_blank_template':
            require(value is True, f'Unmarked template: {path}')
        elif value is not None:
            require(key in allowed and allowed[key] == value, f'Populated template field: {path}')
    visit(template)


PSYCHOLOGY_BLANK_FORMS = {
  "session-review.blank.json": {
    "template_kind": "blank-private-session-review",
    "reported_goal": None,
    "reported_episode": None,
    "source_and_date": None,
    "working_hypothesis": None,
    "important_alternative": None,
    "optional_practice": None,
    "observed_result": None,
    "negative_effect_or_cost": None,
    "next_step": None,
    "recording_authorization": None
  },
  "sport-review.blank.json": {
    "template_kind": "blank-private-sport-review",
    "discipline_and_context": None,
    "conditions_and_source": None,
    "process_goal": None,
    "performance_observation": None,
    "psychological_hypothesis": None,
    "technical_or_physical_alternative": None,
    "practice": None,
    "actual_effect": None,
    "safety_or_adverse_effect": None,
    "next_comparable_check": None,
    "recording_authorization": None
  }
}

def check_psychology_blank(template, path):
    expected_form=PSYCHOLOGY_BLANK_FORMS.get(PurePosixPath(path).name)
    require(expected_form is not None and template==expected_form, f'Filled or unexpected psychological template: {path}')

def check_source_citations(text, path, medical_ids, psychology_ids):
    path = str(path).replace('\\', '/')
    psychology = ('knowledge/psychology/' in path or '/references/psychology/' in path
                  or path.startswith(('docs/psychology/', 'evals/psychology/')))
    registers = {'medical': medical_ids, 'psychology': psychology_ids}
    default_namespace = 'psychology' if psychology else 'medical'
    text = re.sub(r'https?://[^\s)]+', '', text)
    # Consume qualified references together; collisions must not hide an invalid namespace or ID.
    pattern = r'\b(?:(?P<namespace>[\w.:-]+):)?(?P<identifier>S\d{2,})\b'
    for citation in re.finditer(pattern, text):
        namespace = citation.group('namespace') or default_namespace
        require(namespace in registers, f'Unknown source namespace {namespace} in {path}')
        identifier = citation.group('identifier')
        require(identifier in registers[namespace],
                f'Unknown source ID {citation.group(0)} in {path}')

def check_blank_markdown(text, path):
    digest = BLANK_MARKDOWN_SHA256.get(PurePosixPath(path).name)
    require(digest is not None, f'Unreviewed Markdown template: {path}')
    # Normalize line endings only, preserving every other character. Never echo
    # the content of a potentially populated form in validation errors.
    normalized = text.replace('\r\n', '\n')
    require(hashlib.sha256(normalized.encode('utf-8')).hexdigest() == digest,
            f'Populated or changed Markdown template: {path}')


def plugin_paths():
    paths = ROOT_FILES | {'skills/health-record-import/scripts/blood_pressure.py','skills/health-record-import/assets/blood_pressure_ui.mjs','skills/health-record-import/assets/blood_pressure.css', 'skills/health-record-import/scripts/sqlite_snapshot.py', 'skills/health-record-import/scripts/intake_queue.py', 'skills/health-record-import/scripts/accept_owner_report.py', 'skills/psyops-private-records/scripts/psychology_records.py','skills/health-contribute/scripts/source_review.py', 'skills/health-record-import/scripts/psychology_records.py','skills/health-record-import/assets/genetic_labels.json','skills/health-record-import/scripts/genetic_annotation.py','skills/health-record-import/scripts/genetic_evidence.py','skills/health-record-import/scripts/genetic_reports.py','skills/health-record-import/scripts/genetic_marker_query.py','skills/health-record-import/scripts/genetic_staging.py','skills/health-record-import/scripts/lab_dashboard.py','skills/health-record-import/assets/lab_dashboard_ui.mjs','skills/health-record-import/assets/lab_dashboard.css','skills/health-record-import/scripts/medication_chart.py','skills/health-record-import/scripts/medication_reconciliation.py','skills/health-record-import/assets/medication_chart_ui.mjs','skills/health-record-import/assets/medication_chart.css','skills/health-record-import/scripts/plan_archive_sync.py','assets/icon.svg', 'skills/health-record-import/scripts/generate_views.py', 'skills/health-record-import/scripts/build_labs.mjs', 'skills/health-record-import/scripts/lab_identity.py', 'skills/health-record-import/scripts/document_previews.py', 'skills/health-record-import/scripts/medication_timeline.py', 'skills/health-record-import/scripts/record_feedback.py', 'skills/health-record-import/scripts/collect_feedback.py', 'skills/health-record-import/assets/archive-view.html'}
    paths.add('skills/health-record-import/scripts/file_ledger.py')
    for helper in ('archive_access', 'detail_pages', 'followup_register', 'history_search'):
        paths.add('skills/health-record-import/scripts/' + helper + '.py')
    paths.add('skills/health-record-import/scripts/portable_facts.py')
    paths.add('skills/health-record-import/scripts/source_coverage.py')
    paths.add('skills/health-explain/scripts/check_release.py')
    for skill, sources in MAP.items():
        paths.update({f'skills/{skill}/SKILL.md', f'skills/{skill}/agents/openai.yaml'})
        paths.update(f'skills/{skill}/references/{destination(src)}' for src in sources)
    paths.update(f'skills/{skill}/scripts/knowledge_search.py' for skill in SEARCH_SKILLS)
    paths.update(f'skills/{skill}/references/knowledge-search-map.json' for skill in SEARCH_SKILLS)
    return paths


def check_manifest(manifest, paths):
    allowed = {'$schema', 'name', 'version', 'description', 'author', 'homepage', 'repository', 'license', 'keywords', 'extensions'}
    require(set(manifest) <= allowed, 'Unknown portable manifest field')
    require(set(manifest.get('author', {})) <= {'name', 'email', 'url'}, 'Unknown author field')
    require(all(isinstance(v, str) for v in manifest.get('author', {}).values()), 'Invalid author field type')
    require(all(isinstance(v, dict) for v in manifest.get('extensions', {}).values()), 'Invalid extension type')
    require(all(isinstance(v, str) for v in manifest.get('keywords', [])), 'Invalid keywords')
    require(manifest.get('$schema') == 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json', 'Unsupported schema')
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', manifest.get('name', '')) is not None, 'Invalid plugin name')
    require(len(manifest['name']) <= 64, 'Plugin name too long')
    require(re.fullmatch(r'\d+\.\d+\.\d+', manifest.get('version', '')) is not None, 'Invalid release version')
    require(manifest.get('author', {}).get('name'), 'Missing author')
    ext = manifest.get('extensions', {}).get('com.openai', {})
    ui = ext.get('interface', {})
    for key, limit in [('displayName', 30), ('shortDescription', 30), ('longDescription', 4000), ('developerName', 80)]:
        value = ui.get(key, '')
        require(isinstance(value, str) and value.strip() and len(value) <= limit, f'Invalid listing {key}')
    require(ui.get('category'), 'Missing category')
    prompts = ui.get('defaultPrompt', [])
    require(isinstance(prompts, list) and len(prompts) <= 3 and all(isinstance(p, str) and 0 < len(p) <= 128 for p in prompts), 'Invalid prompts')
    for key in ['websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL']:
        u = urlparse(ui.get(key, ''))
        require(u.scheme == 'https' and u.hostname and not u.username and not u.password, f'Invalid public {key}')
    for key in ['composerIcon', 'logo']:
        path = ui.get(key, '')
        require(path.startswith('./') and '..' not in PurePosixPath(path).parts and path[2:] in paths, f'Missing/unsafe {key}')
    onboard = ext.get('onboardingSkill', '')
    require(onboard.startswith('./') and onboard[2:] in paths, 'Missing onboarding skill')
    require('mcpServers' not in manifest and 'apps' not in manifest and 'hooks' not in manifest, 'Unexpected runtime integration')
    require(not any(key in ext for key in ['hooks', 'apps', 'mcpServers']), 'Unexpected extension integration')


def parse_skill(text):
    # Accepted project frontmatter is deliberately small; platform scan is separate.
    require(text.startswith('---\n'), 'Missing skill frontmatter')
    chunks = text.split('---\n', 2)
    require(len(chunks) == 3, 'Unclosed frontmatter')
    fields = {}
    for line in chunks[1].strip().splitlines():
        key, value = line.split(':', 1)
        fields[key.strip()] = value.strip()
    require(set(fields) == {'name', 'description'}, 'Unexpected frontmatter fields')
    require(fields['description'], 'Empty description')
    return fields


def relative_links(text, relative_path, paths):
    for link in re.findall(r'\]\(([^\s)]+)\)', text):
        link = link.split('#')[0]
        if not link or urlparse(link).scheme:
            continue
        require(not link.startswith('/'), f'Absolute file link: {relative_path}')
        resolved = PurePosixPath(relative_path).parent / link
        parts = []
        for part in resolved.parts:
            if part == '..':
                require(parts, f'Escaping link: {relative_path}')
                parts.pop()
            elif part != '.':
                parts.append(part)
        require('/'.join(parts) in paths, f'Missing relative link from {relative_path}: {link}')


def source_files(root=ROOT):
    manifest = root / SOURCE_MANIFEST
    require(not manifest.is_symlink(), f'Symlink forbidden: {SOURCE_MANIFEST}')
    require(manifest.is_file(), 'Missing source-file manifest')
    entries = manifest.read_text(encoding='utf-8').splitlines()
    require(entries and all(entries) and len(entries) == len(set(entries)),
            'Empty/duplicate source-file manifest entry')
    allowed = set()
    for entry in entries:
        rel = PurePosixPath(entry)
        require(not rel.is_absolute() and '..' not in rel.parts and '\\' not in entry
                and ':' not in entry and rel.as_posix() == entry
                and not any(part in SKIP_DIRS for part in rel.parts),
                'Unsafe source-file manifest entry')
        allowed.add(entry)
    require(SOURCE_MANIFEST.as_posix() in allowed, 'Source manifest must list itself')
    files = []
    for path in root.rglob('*'):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        require(not path.is_symlink(), f'Symlink forbidden: {rel}')
        if path.is_file():
            require(rel.as_posix() in allowed, f'Unexpected source file: {rel}')
            files.append(rel)
    require({p.as_posix() for p in files} == allowed, 'Missing allowlisted source file')
    return sorted(files)


def plugin_files(root=ROOT):
    result = []
    allowed = plugin_paths()
    for rel in source_files(root):
        p = rel.as_posix()
        if p in ROOT_FILES or p.startswith('skills/') or p.startswith('assets/'):
            require(p in allowed, f'Unexpected plugin file: {p}')
            require(rel.suffix in TEXT_SUFFIXES or p == 'LICENSE', f'Unexpected plugin file: {p}')
            require(p in {'.codex-plugin/plugin.json','.claude-plugin/plugin.json'} or not any(part.startswith('.') for part in rel.parts), f'Hidden plugin file: {p}')
            result.append(rel)
    require({p.as_posix() for p in result} == allowed, 'Missing plugin file')
    return result


def check_module_index(index, paths, mapping):
    """Each numbered module needs a repository link and an installed route."""
    linked = set(re.findall(r'\]\(([^#)\s]+)(?:#[^)]*)?\)', index))
    shipped = {source for sources in mapping.values() for source in sources}
    for path in sorted(paths):
        if path == 'knowledge/00_INDEX.md' or not re.fullmatch(r'knowledge/\d+_[^/]+\.md', path):
            continue
        require(PurePosixPath(path).name in linked, f'Missing index link: {path}')
        require(path in shipped, f'Module absent from all skills: {path}')


def validate_claims(root):
    from knowledge_search import OTHER_REVIEWS, REVIEW_RELATIONS, _longevity_claim_links, clinical_claim_links, numbered_claim_links
    folder = root / 'knowledge/longevity'
    pins = json.loads((folder / 'claim-review.json').read_text(encoding='utf-8'))['reviews']
    topics = json.loads((root / 'knowledge/clinical/navigation.json').read_text(encoding='utf-8'))
    known = {t['id'] for t in topics['topics']}
    links = _longevity_claim_links(root)['links']
    seen = {row['claim_id'] for row in links}
    for manifest, reader in [('clinical/claim-review.json', clinical_claim_links),
                             ('numbered-claim-review.json', numbered_claim_links)]:
        if not (root / 'knowledge' / manifest).is_file():
            continue
        packet = reader(root)
        require(packet and packet['links'], 'Missing reviewed medical claims')
        require(all(r['status'] in ('locator_recorded', 'conflict_hold') or
                    (r['status'] == 'policy_hold' and r['reviewed_policy_holds'] and
                     not r['review_stale'] and not r['rights_rules']) for r in packet['links']),
                'Clinical claim review stale or restricted')
        ids = {r['claim_id'] for r in packet['links']}
        require(not seen.intersection(ids), 'Duplicate claim IDs across packets')
        seen.update(ids)
    affected = [r['claim_id'] for r in links if r['status'] in ('policy_hold', 'review_stale')]
    require(not affected, 'Review changed claim links: ' + ', '.join(affected))
    required = {r['source_id'] for r in links if r['claim_id'].startswith('prevention.')}
    require(required and required | set(OTHER_REVIEWS) == {p['source_id'] for p in pins},
            'Incomplete statistical review set')
    for pin in pins:
        sid = pin['source_id']
        rows = {r['claim_id']: r for r in links if r['source_id'] == sid}
        require(sorted(rows) == sorted(pin['claim_ids']), 'Review membership changed: ' + sid)
        require(pin['topic_ids'] and set(pin['topic_ids']) <= known, 'Unknown clinical topic: ' + sid)
        basis = pin.get('location_basis')
        if basis is not None:
            require(basis.get('kind') in ('primary_sections', 'abstract_and_caption', 'indexed_primary_excerpt')
                    and basis.get('url', '').startswith('https://') and basis.get('limits'),
                    'Incomplete location basis: ' + sid)
        scope = pin['scope']
        if isinstance(scope, str):
            scope = dict.fromkeys(rows, scope)
        require(pin['relation'] == REVIEW_RELATIONS.get(sid, 'reports')
                and pin['version'] and isinstance(scope, dict)
                and scope.keys() == rows.keys() and all(scope[key] and r['source_location'] == scope[key]
                                                       for key, r in rows.items()), 'Review scope mismatch: ' + sid)
        datetime.date.fromisoformat(pin['location_checked_on'])
        for d in pin['disagreements']:
            require(d['relation'] == 'disagrees_on_field' and d['claim_id'] in rows and
                    d['source_id'] != sid and d['source_location'] and d['version'] and
                    d['reported_value'] != rows[d['claim_id']]['record'][d['field']],
                    'Invalid field disagreement: ' + sid)


def validate(root=ROOT):
    files = source_files(root)
    paths = {p.as_posix() for p in files}
    require('knowledge/clinical/claim-review.json' in paths, 'Missing clinical claim manifest')
    require('knowledge/numbered-claim-review.json' in paths, 'Missing numbered claim manifest')
    check_module_index((root / 'knowledge/00_INDEX.md').read_text(encoding='utf-8'), paths, MAP)
    manifest = json.loads((root / 'plugin.json').read_text(encoding='utf-8'))
    check_manifest(manifest, paths)
    from sync_platforms import expected as platform_expected
    for name,value in platform_expected(root).items():
        require(json.loads((root/name).read_text(encoding='utf8'))==value,'Platform manifest drift: '+name)
    require({p.name for p in (root / 'skills').iterdir() if p.is_dir()} == set(MAP), 'Skill directory/reference map mismatch')
    sources = json.loads((root / 'knowledge/sources.json').read_text(encoding='utf-8'))
    require(len(sources) >= 88, 'Original sources were lost')
    ids = [s['id'] for s in sources]
    require(len(ids) == len(set(ids)), 'Duplicate source ID')
    require(len({s['url'] for s in sources}) == len(sources), 'Duplicate source URL')
    require({f'S{i:02d}' for i in range(1, 89)} <= set(ids), 'Missing original source IDs')
    for s in sources:
        require(set(s) == {'id', 'title', 'url', 'region', 'retrieval_status', 'use', 'checked_on'}, 'Invalid source fields')
        require(all(isinstance(v, str) and v.strip() for v in s.values()), 'Empty source field')
        require(re.fullmatch(r'S\d{2,}', s['id']) is not None, 'Invalid source ID')
        require(urlparse(s['url']).scheme == 'https', 'Non-HTTPS source URL')
        datetime.date.fromisoformat(s['checked_on'])
    psychology=json.loads((root/'knowledge/psychology/sources.json').read_text(encoding='utf-8'))
    psychological_ids={source['id'] for source in psychology['sources']}
    require(len(psychological_ids)==len(psychology['sources'])==psychology['source_count'], 'Invalid psychological source count or IDs')
    require({f'S{i:02d}' for i in range(1,103)} <= psychological_ids, 'Original psychology sources were lost')
    for source in psychology['sources']:
        require(all(source.get(key) for key in ['id','title','url','access','checked_at','limitations']), 'Incomplete psychological source')
        require(re.fullmatch(r'S\d{2,}', source['id']) is not None, 'Invalid psychological source ID')
        require(urlparse(source['url']).scheme=='https','Non-HTTPS psychology source')
        datetime.date.fromisoformat(source['checked_at'])
    require((root/'skills/psyops-private-records/scripts/psychology_records.py').read_bytes()==(root/'skills/health-record-import/scripts/psychology_records.py').read_bytes(),'Stale psychological summary helper')
    from source_catalog import catalog, validate_import_amendments
    validate_import_amendments(root)
    from source_policy import validate_active_citations
    validate_active_citations(root)
    from knowledge_search import _use_reviews
    _use_reviews(root)
    require(json.loads((root/'knowledge/source-catalog.json').read_text(encoding='utf-8'))==catalog(root),'Stale unified source catalog')
    require((root/'skills/health-contribute/scripts/source_review.py').read_bytes()==(root/'scripts/source_review.py').read_bytes(),'Stale bundled source review helper')
    for skill in SEARCH_SKILLS:
        require((root/'skills'/skill/'scripts/knowledge_search.py').read_bytes() == (root/'scripts/knowledge_search.py').read_bytes(),
                f'Stale bundled knowledge search helper: {skill}')
    with (root / 'knowledge/sources.csv').open(newline='',encoding='utf-8') as f:
        require(list(csv.DictReader(f)) == sources, 'CSV differs from canonical JSON')
    for rel, wanted in expected(root).items():
        require((root / rel).is_file() and (root / rel).read_bytes() == wanted, f'Stale/missing generated reference: {rel}')
    validate_claims(root)
    actual_refs = {p for p in files if p.parts[0] == 'skills' and len(p.parts) > 2 and p.parts[2] == 'references'}
    require(actual_refs == set(expected(root)), 'Unexpected reference file')
    for name in MAP:
        text = (root / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')
        require(parse_skill(text)['name'] == name, f'Skill name mismatch: {name}')
        require('TODO' not in text, f'Unfinished skill: {name}')
        require(len(text.splitlines()) <= 500, f'Skill too long: {name}')
    for rel in files:
        if rel.suffix not in TEXT_SUFFIXES and rel.name not in {'LICENSE', 'CODEOWNERS', '.gitignore', '.gitattributes'}:
            raise ValueError(f'Unexpected binary/source file: {rel}')
        text = (root / rel).read_text(encoding='utf-8')
        privacy_check(text, rel)
        if rel.suffix == '.json':
            data = json.loads(text)
            if '.template.' in rel.name:
                check_blank(data, rel)
        if rel.suffix == '.md':
            if '.template.' in rel.name:
                check_blank_markdown(text, rel.as_posix())
            relative_links(text, rel.as_posix(), paths)
            check_source_citations(text,rel.as_posix(),set(ids),psychological_ids)
    icon = (root / 'assets/icon.svg').read_text(encoding='utf-8')
    require('viewBox="0 0 256 256"' in icon and '<script' not in icon and 'href=' not in icon, 'Invalid/external icon')
    require('pull_request_target:' not in (root / '.github/workflows/ci.yml').read_text(encoding='utf-8'), 'Unsafe PR trigger')
    for name in ['ci.yml', 'release.yml']:
        workflow = (root / '.github/workflows' / name).read_text(encoding='utf-8')
        require(all(re.fullmatch(r'[^@]+@[a-f0-9]{40}', action) for action in re.findall(r'uses: (\S+)', workflow)), f'Unpinned action in {name}')
    installed = {p.as_posix() for p in plugin_files(root)}
    for rel in plugin_files(root):
        if rel.suffix == '.md':
            relative_links((root / rel).read_text(encoding='utf-8'), rel.as_posix(), installed)
    from clinical_navigation import validate_clinical
    clinical = validate_clinical(root)
    from update_clinical_index import render as clinical_index
    require((root / 'knowledge/clinical/CLINICAL_INDEX.md').read_text(encoding='utf-8') == clinical_index(root),
            'Stale clinical reading index')
    return {**clinical, 'version': manifest['version'], 'skills': len(MAP), 'sources': len(sources)+len(psychological_ids), 'medical_sources': len(sources), 'psychology_sources': len(psychological_ids), 'source_files': len(files),
            'validation': 'local structure/content checks only; not clinical or platform certification'}


def validate_zip(path):
    expected_paths = plugin_paths()
    require(Path(path).stat().st_size <= MAX_ARCHIVE_BYTES, 'Compressed archive exceeds project size limit')
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)), 'Duplicate archive members')
        require('plugin.json' in names, 'Manifest must be at archive root')
        require(sum(i.file_size for i in z.infolist()) <= MAX_ARCHIVE_BYTES, 'Archive exceeds project size limit')
        for i in z.infolist():
            p = PurePosixPath(i.filename)
            require(not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename, 'Unsafe archive path')
            require(not stat.S_ISLNK(i.external_attr >> 16), 'Archive symlink')
            allowed = i.filename in expected_paths
            require(allowed, 'Unexpected archive member')
            require(i.filename in {'.codex-plugin/plugin.json','.claude-plugin/plugin.json'} or not any(part.startswith('.') for part in p.parts), 'Hidden archive member')
            text = z.read(i).decode('utf-8')
            privacy_check(text, p)
            if p.suffix == '.md':
                if '.template.' in p.name:
                    check_blank_markdown(text, i.filename)
                relative_links(text, i.filename, set(names))
            if '.template.' in p.name and p.suffix == '.json':
                check_blank(json.loads(text), p)
        manifest = json.loads(z.read('plugin.json'))
        check_manifest(manifest, set(names))
        skills = {p.split('/')[1] for p in names if p.startswith('skills/') and p.endswith('/SKILL.md')}
        require(skills == set(MAP), 'Wrong archive skills')
        require(set(names) == expected_paths, 'Missing plugin archive member')
        require(z.testzip() is None, 'Corrupt archive')


if __name__ == '__main__':
    print(json.dumps(validate(), indent=2))
