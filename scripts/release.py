"""Publish a checked main snapshot without removing previous releases."""
import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = 'Osintsevse/health-evidence-companion'


def run(args, root=ROOT, allowed=(0,)):
    result = subprocess.run(args, cwd=root, capture_output=True, text=True)
    if result.returncode not in allowed:
        # A failed lookup is not a missing release; do not log token/error bodies.
        raise RuntimeError(f'{args[0]} command failed (exit {result.returncode})')
    return result


def release_tag(version, repository, event, ref):
    if repository != REPO:
        raise ValueError('Release publication is restricted to the maintainer repository')
    tag = 'v' + version
    if stable_version(tag) is None:
        raise ValueError('Expected a stable X.Y.Z manifest version')
    if not ((event in {'push', 'workflow_dispatch'} and ref == 'refs/heads/main')
            or (event == 'push' and ref == 'refs/tags/' + tag)):
        raise ValueError('Expected main or a pushed tag matching the manifest version')
    return tag


def stable_version(tag):
    match = re.fullmatch(r'v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', tag)
    return tuple(map(int, match.groups())) if match else None


def disposition(existing, head, tag_commit):
    if existing and not existing['draft']:
        if existing.get('prerelease'):
            raise ValueError('Existing prerelease needs explicit maintainer review')
        return 'skip'
    if tag_commit and tag_commit != head:
        raise ValueError('Version tag points elsewhere; bump the version rather than move it')
    if existing and not tag_commit and existing.get('target_commitish') != head:
        raise ValueError('Draft targets a different commit; do not reuse its version')
    return 'resume' if existing else 'create'


def expected_assets(root, version):
    names = ['health-evidence-companion-chatgpt-plugin.zip',
             f'health-evidence-companion-{version}-source.zip',
             'SETUP.md', 'SETUP_PROMPT.txt',
             'SHA256SUMS.txt', 'build-report.json']
    report = json.loads((root / 'dist/build-report.json').read_text())
    if report['version'] != version:
        raise ValueError('Build report and manifest version differ')
    platform_hashes=report.get('platform_sha256',{})
    if set(platform_hashes) != {'health-evidence-companion-claude-skills.zip', 'PLATFORMS.md'}:
        raise ValueError('Missing or unexpected platform assets')
    names+=list(platform_hashes)
    hashes = {name: hashlib.sha256((root / 'dist' / name).read_bytes()).hexdigest()
              for name in names}
    if set(report['sha256']) != set(names[:4]):
        raise ValueError('Build report is missing expected asset checksums')
    if any(hashes.get(name) != digest for name, digest in report['sha256'].items()):
        raise ValueError('Built asset differs from its recorded checksum')
    if any(hashes[name]!=digest for name,digest in platform_hashes.items()):
        raise ValueError('Platform asset differs from its recorded checksum')
    sums = ''.join(f'{hashes[name]}  {name}\n' for name in names[:4]+list(platform_hashes))
    if (root / 'dist/SHA256SUMS.txt').read_text() != sums:
        raise ValueError('Checksum file differs from the built assets')
    return hashes


def missing_assets(existing, hashes):
    assets = {asset['name']: asset for asset in existing.get('assets', [])}
    if len(assets) != len(existing.get('assets', [])):
        raise ValueError('Duplicate asset names; inspect the release before retrying')
    if set(assets) - set(hashes):
        raise ValueError('Unexpected assets in the release; inspect it before publication')
    for name, asset in assets.items():
        if asset.get('state') != 'uploaded' or asset.get('digest') != 'sha256:' + hashes[name]:
            raise ValueError('Existing release asset differs or is unverifiable; do not overwrite')
    return sorted(set(hashes) - set(assets))


def list_releases(command):
    # Listing with publisher permissions includes drafts; lookup by tag may not.
    pages = json.loads(command(['gh', 'api', '--paginate', '--slurp',
                                f'repos/{REPO}/releases']).stdout)
    return [item for page in pages for item in page]


def published_stable(releases):
    for release in releases:
        if release['draft'] or release['prerelease']:
            continue
        version = stable_version(release['tag_name'])
        if version is not None:
            yield version, release


def superseded(tag, releases):
    current_version = stable_version(tag)
    if any(version > current_version for version, _ in published_stable(releases)):
        print(f'Skipping {tag}: a newer stable release is already published.')
        return True
    return False


def notes(root, version, head):
    text = (root / 'CHANGELOG.md').read_text(encoding='utf-8')
    match = re.search(r'^## ' + re.escape(version) + r' [-\u2013\u2014] [^\n]*\n(.*?)(?=^## |\Z)',
                      text, flags=re.M | re.S)
    if not match:
        raise ValueError('Missing changelog section for the release version')
    url = f'https://github.com/{REPO}/releases/download/v{version}'
    return f"""## ChatGPT plugin

**[Download health-evidence-companion-chatgpt-plugin.zip]({url}/health-evidence-companion-chatgpt-plugin.zip)**

Use this one ZIP for Health, including all six PsyOps skills. In ChatGPT on the web, where available, use Plugins → Add from archive. To update, use Plugins → Manage → Health Evidence Companion → View details → … → Edit → … → Upload new version. Select the ZIP and wait for upload confirmation. Check version **{version}** in a fresh chat. See [setup steps]({url}/SETUP.md) for alternatives. Availability depends on workspace permissions. This release does not publish a directory listing.

## Other downloads

| File | When to use it |
| --- | --- |
| [health-evidence-companion-claude-skills.zip]({url}/health-evidence-companion-claude-skills.zip) | Claude chat or Cowork. Extract once and upload individual skill ZIPs in Claude Skills. |
| [SETUP.md]({url}/SETUP.md) | ChatGPT installation and verification steps. |
| [SETUP_PROMPT.txt]({url}/SETUP_PROMPT.txt) | Text to paste into Plugin Creator. |
| [PLATFORMS.md]({url}/PLATFORMS.md) | Codex and Claude Code marketplace commands and Claude Skills setup. |
| `health-evidence-companion-{version}-source.zip` | Reviewed source bundle for contributors. |
| Source code (zip) and Source code (tar.gz) | GitHub snapshots of the tagged repository for development. |
| SHA256SUMS.txt | Verify the three ZIPs and three setup files uploaded by the build. |
| build-report.json | File counts, hashes and local checks. These do not certify clinical accuracy or platform installation. |

## Changes in v{version}

{match.group(1).strip()}

Source commit: {head}
"""


def asset_label(name):
    labels = {
        'health-evidence-companion-chatgpt-plugin.zip': 'ChatGPT plugin - download this ZIP',
        'health-evidence-companion-claude-skills.zip': 'Claude Skills - extract first',
        'SETUP.md': 'ChatGPT setup guide',
        'SETUP_PROMPT.txt': 'ChatGPT Plugin Creator prompt',
        'PLATFORMS.md': 'Codex and Claude guide',
        'SHA256SUMS.txt': 'Download checksums',
        'build-report.json': 'Build details and local checks',
    }
    return f"{labels.get(name, 'Contributor source bundle')} - {name}"


def publish(root=ROOT, env=None, command=None):
    env = os.environ if env is None else env
    command = (lambda args, allowed=(0,): run(args, root, allowed)) if command is None else command
    version = json.loads((root / 'plugin.json').read_text())['version']
    tag = release_tag(version, env.get('GITHUB_REPOSITORY'), env.get('GITHUB_EVENT_NAME'),
                      env.get('GITHUB_REF'))
    head = command(['git', 'rev-parse', 'HEAD']).stdout.strip()
    if head != env.get('GITHUB_SHA'):
        raise ValueError('Checked-out commit differs from the workflow commit')
    command(['git', 'merge-base', '--is-ancestor', head, 'refs/remotes/origin/main'])
    releases = list_releases(command)
    if superseded(tag, releases):
        return {'action': 'superseded', 'tag': tag}
    existing = next((release for release in releases if release['tag_name'] == tag), None)
    has_tag = command(['git', 'show-ref', '--verify', '--quiet', 'refs/tags/' + tag],
                      allowed=(0, 1)).returncode == 0
    tag_commit = (command(['git', 'rev-parse', 'refs/tags/' + tag + '^{commit}']).stdout.strip()
                  if has_tag else None)
    action = disposition(existing, head, tag_commit)
    if action == 'skip':
        print(f'Published {tag} already exists; its tag and assets are retained. Bump the version for new contents.')
        return {'action': action, 'tag': tag}
    hashes = expected_assets(root, version)
    release_notes = root / 'dist/RELEASE_NOTES.md'
    release_notes.write_text(notes(root, version, head), encoding='utf-8')
    if action == 'create':
        request = root / 'dist/RELEASE_REQUEST.json'
        request.write_text(json.dumps({'tag_name': tag, 'target_commitish': head,
                                      'name': 'Health Evidence Companion ' + tag,
                                      'body': release_notes.read_text(), 'draft': True,
                                      'prerelease': False}), encoding='utf-8')
        # The creation response identifies this draft even if the release listing
        # has not updated yet. Never create twice or guess a release ID.
        existing = json.loads(command(['gh', 'api', '--method', 'POST',
                                       f'repos/{REPO}/releases', '--input', str(request)]).stdout)
    if not isinstance(existing, dict) or type(existing.get('id')) is not int or existing['id'] <= 0:
        raise ValueError('GitHub did not return a valid release ID; inspect its state')
    endpoint = f'repos/{REPO}/releases/{existing["id"]}'
    draft = json.loads(command(['gh', 'api', endpoint]).stdout)
    if not draft['draft'] or draft['tag_name'] != tag:
        raise ValueError('Release changed during publication; inspect its state')
    disposition(draft, head, tag_commit)
    # Validate all existing assets before any upload, then fill only missing ones.
    for name in missing_assets(draft, hashes):
        command(['gh', 'release', 'upload', tag, str(root / 'dist' / name) + '#' + asset_label(name)])
    uploaded = json.loads(command(['gh', 'api', endpoint]).stdout)
    if missing_assets(uploaded, hashes):
        raise ValueError('Release assets are incomplete; leave the release as a draft')
    # Recheck after uploading in case a release was published outside this workflow.
    if superseded(tag, list_releases(command)):
        return {'action': 'superseded', 'tag': tag}
    published = json.loads(command(['gh', 'api', '--method', 'PATCH',
                                    f'repos/{REPO}/releases/{draft["id"]}',
                                    '-F', 'draft=false', '-f', 'make_latest=legacy']).stdout)
    if published['draft'] or published['tag_name'] != tag or published['prerelease']:
        raise ValueError('GitHub did not confirm publication')
    if type(published['id']) is not int or published['id'] != existing['id']:
        raise ValueError('Published release ID changed; inspect the release before retrying')
    if missing_assets(published, hashes):
        raise ValueError('Published assets are incomplete; inspect the release before retrying')
    print(published['html_url'])
    if env.get('GITHUB_STEP_SUMMARY'):
        with Path(env['GITHUB_STEP_SUMMARY']).open('a') as summary:
            summary.write(f'Published [{tag}]({published["html_url"]}).\n\n'
                          f'[Download {tag} ChatGPT plugin ZIP](https://github.com/{REPO}/releases/download/{tag}/health-evidence-companion-chatgpt-plugin.zip).\n')
    return {'action': action, 'tag': tag, 'url': published['html_url'],
            'receipt': {'id': published['id'], 'tag': tag, 'hashes': hashes}}


def stable_history(command):
    history = []
    ids = set()
    versions = set()
    for release in list_releases(command):
        rid = release['id']
        if type(rid) is not int or rid <= 0 or rid in ids:
            raise ValueError('Invalid or duplicate release ID')
        ids.add(rid)
        if type(release['draft']) is not bool or type(release['prerelease']) is not bool:
            raise ValueError('Ambiguous release status')
        version = stable_version(release['tag_name'])
        if release['draft'] or release['prerelease'] or version is None:
            continue
        if version in versions:
            raise ValueError('Duplicate stable version')
        versions.add(version)
        history.append((version, rid))
    return sorted(history, reverse=True)


def verify_identity(release, expected):
    if (release['draft'] is not False or release['prerelease'] is not False
            or type(release['id']) is not int
            or (stable_version(release['tag_name']), release['id']) != expected):
        raise ValueError('Release identity or status changed during retention')


def maintain(receipt, command=run, *, execute=False):
    """Keep the published version and its immediate stable predecessor. Never touch Git refs."""
    version = stable_version(receipt['tag'])
    hashes = receipt['hashes']
    if (version is None or type(receipt['id']) is not int or receipt['id'] <= 0
            or not hashes or not all(re.fullmatch('[0-9a-f]{64}', h) for h in hashes.values())):
        raise ValueError('Invalid publication receipt')
    history = stable_history(command)
    if not history or history[0] != (version, receipt['id']):
        raise ValueError('Publication is not the newest stable release')
    endpoint = f'repos/{REPO}/releases'
    planned = list(reversed(history[2:]))
    for candidate in planned:
        # Abort on additions, removals or retagging. Do not expand the initial plan.
        if stable_history(command) != history:
            raise ValueError('Stable history changed during retention')
        for expected in (history[1], candidate):
            current = json.loads(command(['gh', 'api', f'{endpoint}/{expected[1]}']).stdout)
            verify_identity(current, expected)
        latest = json.loads(command(['gh', 'api', endpoint + '/latest']).stdout)
        verify_identity(latest, history[0])
        if missing_assets(latest, hashes):
            raise ValueError('Latest assets incomplete during retention')
        tag = 'v' + '.'.join(map(str, candidate[0]))
        if execute:
            command(['gh', 'api', '--method', 'DELETE', f'{endpoint}/{candidate[1]}'])
            history.pop()
            print(f'Removed release {tag}, preserved Git tag')
        else:
            print(f'Would remove release {tag}, preserving Git tag')
    return planned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--maintain', action='store_true',
                        help='Check the retention plan. Add --execute to apply it in the maintenance job.')
    args = parser.parse_args()
    if args.maintain:
        receipt = json.loads(os.environ['PUBLICATION_RECEIPT'])
        env = os.environ
        version = json.loads((ROOT / 'plugin.json').read_text())['version']
        tag = release_tag(version, env.get('GITHUB_REPOSITORY'), env.get('GITHUB_EVENT_NAME'),
                          env.get('GITHUB_REF'))
        if (receipt['tag'] != tag or env.get('GITHUB_REF') != 'refs/heads/main'
                or run(['git', 'rev-parse', 'HEAD']).stdout.strip() != env.get('GITHUB_SHA')
                or (args.execute and (env.get('GITHUB_JOB') != 'retain-stable'
                                      or env.get('LATEST_CONFIRMED') != 'true'))):
            raise ValueError('Retention requires the verified main publication')
        maintain(receipt, execute=args.execute)
        return
    if not args.execute:
        print('No changes made. GitHub Actions uses --execute after main validation/build.')
        return
    result = publish()
    if result['action'] != 'superseded' and os.environ.get('GITHUB_OUTPUT'):
        with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as output:
            output.write(f"tag={result['tag']}\n")
            if 'receipt' in result:
                output.write('receipt=' + json.dumps(result['receipt']) + '\n')


if __name__ == '__main__':
    main()
