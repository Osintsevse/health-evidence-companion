"""Checked local entry point for an authorized file-ledger-v1 archive."""
import argparse
import json
from pathlib import Path
import sys

import file_ledger as ledger
from detail_pages import audit_details, repair_details
from followup_register import build_register
from history_search import search


def inside(root, relative):
    """Reject traversal, redirected paths and ambiguous cross-platform separators."""
    if not isinstance(relative, str) or not relative or '\\' in relative or ':' in relative:
        raise ValueError('Expected an archive-relative path')
    path = Path(relative)
    candidate = root / path
    if path.is_absolute() or '..' in path.parts or candidate.resolve() != candidate:
        raise ValueError('Invalid archive path')
    return candidate


def check_binding(binding, state):
    """An independently retained checkpoint must still be a prefix of this chain."""
    previous = binding['checkpoint']
    recorded = previous['events']
    if previous['base_sha256'] != state['base_sha256'] or not isinstance(recorded, dict):
        raise ValueError('Wrong archive base')
    # load() inserts events in chain order. JSON key order in the receipt is immaterial.
    prefix = list(state['events'].items())[:len(recorded)]
    if recorded != dict(prefix) or (prefix and previous['head'] != prefix[-1][0]):
        raise ValueError('Archive predates or diverges from the trusted checkpoint')


def open_archive(entry):
    """Read only the configured local archive. Never scan other profiles or fallback copies."""
    binding = ledger.read(entry)
    if binding['schema'] != 'archive-entry-v1' or not binding['record_id'].strip():
        raise ValueError('Invalid entry')
    name = binding['root']
    if name != '.' and (not name or not Path(name).is_absolute()):
        raise ValueError('Use a verified absolute root or a portable entry in the archive root')
    declared = entry.absolute().parent / name
    root = declared.resolve(strict=True)
    if declared != root:
        raise ValueError('Use the verified directory, not a redirected root')
    config_path = inside(root, binding['config'])
    cfg = ledger.read(config_path)
    owner = binding['record_id']
    if cfg['record_id'] != owner or cfg['ledger_format'] != ledger.FORMAT:
        raise ValueError('Check owner and ledger format')
    if cfg.get('destination', '.') != '.':
        destination = Path(cfg['destination'])
        if not destination.is_absolute() or destination.resolve(strict=True) != root:
            raise ValueError('Conflicting destination')
    base = inside(root, cfg['authoritative_ledger'])
    if base.name != 'base.json':
        raise ValueError('Expected the configured base.json')
    folder = base.parent
    if (folder/'.writer').exists():
        raise ValueError('Archive writer active or interrupted')
    tables, state = ledger.load(folder, owner)
    check_binding(binding, state)
    if not binding['checkpoint']['events'] and binding['checkpoint']['head'] != ledger.read(base)['base_id']:
        raise ValueError('Check initial checkpoint')
    ledger.verify(folder, owner)
    settings = {}
    if 'history_settings' in cfg:
        settings = ledger.read(inside(root, cfg['history_settings']))
        if settings['record_id'] != owner or settings['base_sha256'] != state['base_sha256']:
            raise ValueError('Wrong private settings')
    return root, cfg, folder, tables, state, settings


def run(entry, action, *, query=None, as_of=None):
    root, cfg, folder, tables, state, settings = open_archive(entry)
    result = dict(head=state['head'], event_count=len(state['events']),
                  index_verified=True, cloud_verified=False)
    if action == 'search':
        result['matches'] = search(tables, query, settings.get('aliases'), settings.get('document_tags'))
    elif action == 'followups':
        result['as_of'] = as_of
        result['followups'] = build_register(tables, as_of, settings.get('reviews'))
    elif action in ('check', 'repair-details'):
        if 'reader_folder' in cfg:
            reader = inside(root, cfg['reader_folder'])
            if (reader == root or not reader.is_dir() or reader.is_relative_to(folder)
                    or folder.is_relative_to(reader/'details')):
                raise ValueError('Invalid reader directory')
            if action == 'repair-details':
                if (root/'.view-writer.lock').exists():
                    raise ValueError('Reader is being regenerated')
                result['created'] = repair_details(
                    tables, reader, archive_root=root, originals=settings.get('originals'),
                    labels=settings.get('detail_labels'))
            result['missing_details'] = audit_details(tables, reader)
        elif action == 'repair-details':
            raise ValueError('No configured reader')
        else:
            result['missing_details'] = None
    else:
        raise ValueError('Unknown archive operation')
    if ((folder/'.writer').exists() or ledger.load(folder, cfg['record_id'])[1] != state
            or ledger.read(folder/'checkpoint.json') != state):
        raise ValueError('Archive changed, verify again')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entry', required=True, type=Path, help='Trusted private archive-entry-v1 JSON')
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('check')
    commands.add_parser('search').add_argument('--query', help='Omit to read one private line on stdin')
    commands.add_parser('followups').add_argument('--as-of', required=True, help='Local YYYY-MM-DD')
    commands.add_parser('repair-details', help='Create missing reader notes only with write authorization')
    args = parser.parse_args()
    try:
        if args.action == 'search' and args.query is None:
            args.query = sys.stdin.readline().strip()
        out = run(**vars(args))
    except (OSError, KeyError, TypeError, AttributeError, ValueError, RuntimeError, IndexError):
        parser.exit(2, 'Archive operation incomplete. Check binding, files, versions, arguments and '
                    'writer state. Inspect any partial repairs before retrying.\n')
    print(json.dumps(out, ensure_ascii=True))


if __name__ == '__main__':
    main()
