"""Build Claude uploads from reviewed content."""
import io,json,shutil,zipfile,hashlib
from pathlib import Path
from functools import lru_cache
from validate import plugin_files
from sync_references import MAP

COMPACT_REGISTRIES = {
    'source-catalog.json', 'sources.json',
    'knowledge-search-map.json', 'source-use-policy.json',
    'source-review.json', 'routes.json',
    'psychology/sources.json', 'claim-review.json', 'numbered-claim-review.json',
    'search-aliases.json', 'navigation.json', 'terminology.json',
}


@lru_cache(maxsize=8)
def registry_bytes(raw):
    """Keep standard JSON and one searchable record per line in skill copies."""
    def compact(item):
        return json.dumps(item, ensure_ascii=True, separators=(',', ':'))

    def rows(items):
        return '[\n' + ',\n'.join(map(compact, items)) + '\n]'

    data = json.loads(raw)
    if isinstance(data, list):
        text = rows(data)
    else:
        fields = [compact(key) + ':' + (rows(value) if isinstance(value, list) else compact(value))
                  for key, value in data.items()]
        text = '{\n' + ',\n'.join(fields) + '\n}'
    packed = (text + '\n').encode('ascii')
    if json.loads(packed) != data:
        raise ValueError('Registry content changed during packing')
    return packed


def upload_bytes(root, rel):
    raw = (root / rel).read_bytes()
    if len(rel.parts) < 4 or rel.parts[0] != 'skills' or rel.parts[2] != 'references':
        return raw
    name = Path(*rel.parts[3:]).as_posix()
    if name == '01_SOURCE_MAP.md' and rel.parts[1] != 'health-research':
        # These skills already ship the same source records in the qualified catalog.
        guide, marker, _ = raw.partition(b'\n## Entries\n')
        if not marker or not (root / rel.parent / 'source-catalog.json').is_file():
            raise ValueError('Missing source map boundary or standalone catalog')
        return guide + (
            b'\n## Entries\n\n'
            b'Look up each medical ID or title in [the qualified catalog](source-catalog.json). '
            b'Use [the search guide](knowledge-search.md) for field defaults and source checks.\n'
        )
    if name not in COMPACT_REGISTRIES:
        return raw
    packed = registry_bytes(raw)
    return packed if len(packed) < len(raw) else raw


def build_platforms(root,dest):
    allowed=plugin_files(root);bundle=dest/'health-evidence-companion-claude-skills.zip'
    with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for skill in sorted(MAP):
            buffer=io.BytesIO()
            with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as single:
                prefix='skills/'+skill+'/'
                for rel in sorted(allowed):
                    if not rel.as_posix().startswith(prefix):continue
                    name=skill+'/'+rel.as_posix()[len(prefix):];item=zipfile.ZipInfo(name,(2026,1,1,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o100644<<16
                    single.writestr(item, upload_bytes(root, rel), compresslevel=9)
            item=zipfile.ZipInfo(skill+'.zip',(2026,1,1,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o100644<<16;z.writestr(item,buffer.getvalue())
    guide=dest/'PLATFORMS.md';shutil.copyfile(root/'docs/platforms.md',guide)
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [bundle,guide]}
