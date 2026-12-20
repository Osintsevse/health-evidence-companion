"""Build the PsyOps Project from reviewed Health modules without a second source tree."""
import json
import re
import zipfile
from urllib.parse import urlparse

from sync_references import PSYCHOLOGY_FILES
from validate import privacy_check, require

PROJECT_ZIP = 'psyops-chatgpt-project.zip'
MODULES = tuple(name for name in PSYCHOLOGY_FILES if re.fullmatch(r'\d{2}_[A-Z0-9_]+\.md', name))
LANGUAGE_RULE = "Respond in the user's current language unless they request another."


def source_policy(root, records):
    raw = (root / 'knowledge/clinical/source-use-policy.json').read_text(encoding='utf-8')
    rules = json.loads(raw)['rules']
    require(rules, 'Missing source-use rules')
    lines = ['## Source-use policy', '',
             'These rules override historical classifications and register entries. '
             'Check every URL. If no rule matches, permission remains unknown.', '']
    for rule in rules:
        suffix = rule['host_suffix']
        ids = []
        for record in records:
            url = urlparse(record['url'])
            host = url.hostname or ''
            if (host == suffix or host.endswith('.' + suffix)) and url.path.startswith(rule['path_prefix']):
                ids.append(record['id'])
        if ids:
            lines.append(f"- {', '.join(ids)} — {rule['id']} — {rule['action']}")
    lines.extend(['', 'source-use-policy.json', '', '```json', raw.rstrip(), '```'])
    return '\n'.join(lines)


def project_files(root):
    folder = root / 'knowledge/psychology'
    guides = root / 'docs/psyops-project'
    version = json.loads((root / 'plugin.json').read_bytes())['version']
    register = (folder / 'sources.json').read_bytes()
    records = json.loads(register)['sources']
    count = len(records)
    # Link to headings in the combined document. Only the register is uploaded separately.
    def link(match):
        label, target = match.groups()
        if target in MODULES:
            return f'[{label}](#module-{target[:2]})'
        if target == 'sources.json':
            return '`SOURCE_REGISTER.json`'
        if target in {'SOURCES.md', 'QUALITY_REVIEW.md', 'CHANGELOG.md'}:
            return f'[{label}](https://github.com/Osintsevse/health-evidence-companion/blob/v{version}/knowledge/psychology/{target})'
        require(target.startswith(('https://', 'http://', '#')), f'Unmapped Project link in {name}')
        return match.group(0)

    parts = [
        f'# PsyOps for adults — Health Evidence Companion {version}\n\n'
        f'{len(MODULES)} modules and {count} psychology source records. '
        'References to sources.json mean SOURCE_REGISTER.json. '
        'Source IDs refer to psychology unless explicitly qualified. '
        'Original review dates and reading limits apply.',
        source_policy(root, records),
    ]
    for name in MODULES:
        text = (folder / name).read_text(encoding='utf-8').strip()
        require(text, f'Empty psychology module: {name}')
        text = re.sub(r'\[([^\]\n]+)\]\(([^)\n]+)\)', link, text)
        parts.append(f'## Module {name[:2]}\n\nSource module: {name}\n\n{text}')

    members = {name: (root / name).read_bytes() for name in ('LICENSE', 'PRIVACY.md', 'TERMS.md')}
    for name in ('START_HERE.md', 'PROJECT_INSTRUCTIONS.md'):
        members[name] = (guides / name).read_bytes()
    members['PROJECT_KNOWLEDGE.md'] = ('\n\n---\n\n'.join(parts) + '\n').encode('utf-8')
    members['SOURCE_REGISTER.json'] = register
    for name, data in members.items():
        require(data.strip(), f'Empty Project file: {name}')
        privacy_check(data.decode('utf-8'), name)
    require(LANGUAGE_RULE in members['PROJECT_INSTRUCTIONS.md'].decode('utf-8').splitlines(),
            'Missing Project language rule')
    return members


def build_project(root, dest):
    members = project_files(root)
    path = dest / PROJECT_ZIP
    with zipfile.ZipFile(path, 'w') as archive:
        for name, data in sorted(members.items()):
            item = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            item.external_attr = 0o100644 << 16
            archive.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(path) as archive:
        require(archive.namelist() == sorted(members), 'Unexpected Project archive contents')
        for name, data in members.items():
            require(archive.read(name) == data, f'Project file mismatch: {name}')
    return path
