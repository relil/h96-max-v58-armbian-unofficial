#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RELEASES = [('ubuntu', 'noble', '24.04 LTS'), ('ubuntu', 'resolute', '26.04 LTS'),
            ('debian', 'trixie', '13'), ('debian', 'forky', 'testing')]


def inventory():
    profiles = []
    exclusions = []
    for distro, release, version in RELEASES:
        rows = json.loads(subprocess.check_output([
            sys.executable, str(ROOT / 'catalog/parse_desktop_yaml.py'), str(ROOT / 'catalog/yaml'),
            '--list-json', release, 'arm64', '--filter', 'all'], text=True))
        for row in rows:
            if not row['available']:
                exclusions.append({'distribution': distro, 'release': release, **row})
                continue
            profiles.append({'id': f'h96-v58-{distro}-{release}-{row["name"]}',
                             'distribution': distro, 'release': release, 'version': version,
                             'desktop': row['name'], 'status': row['status'],
                             'tiers': ['minimal', 'mid', 'full'], 'minimal': False})
        for kind in ['server', 'minimal']:
            profiles.append({'id': f'h96-v58-{distro}-{release}-{kind}',
                             'distribution': distro, 'release': release, 'version': version,
                             'desktop': None, 'status': 'server', 'tiers': [], 'minimal': kind == 'minimal'})
    return profiles, exclusions


def content(profile):
    text = '# SPDX-License-Identifier: GPL-2.0-or-later\n'
    text += 'source "${USERPATCHES_PATH}/config-h96-v58-common.conf"\n\n'
    text += f'RELEASE={profile["release"]}\n'
    text += f'BUILD_MINIMAL={"yes" if profile["minimal"] else "no"}\n'
    text += f'BUILD_DESKTOP={"yes" if profile["desktop"] else "no"}\n'
    if profile['desktop']:
        text += f'DESKTOP_ENVIRONMENT={profile["desktop"]}\nDESKTOP_TIER=${{DESKTOP_TIER:-mid}}\n'
    return text


def generate(check=False):
    profiles, excluded = inventory()
    files = {ROOT / 'profiles.json': json.dumps(profiles, indent=2) + '\n',
             ROOT / 'catalog/excluded.json': json.dumps(excluded, indent=2) + '\n'}
    for profile in profiles:
        files[ROOT / f'payload/userpatches/config-{profile["id"]}.conf'] = content(profile)
    rows = ['# Build profiles', '', 'All profiles target arm64, Linux 7.3.6, and U-Boot v2026.10.',
            'Desktop profiles accept minimal, mid, and full application tiers.',
            'The default desktop tier is mid.',
            'Server profiles contain no desktop.',
            'Forky uses Debian testing. Xmonad carries the upstream unsupported status.', '',
            '| Profile | Desktop | Status |', '|---|---|---|']
    for profile in profiles:
        rows.append(f'| `{profile["id"]}` | {profile["desktop"] or ("minimal server" if profile["minimal"] else "server")} | {profile["status"]} |')
    rows += ['', 'Unavailable arm64 combinations appear in [excluded.json](../catalog/excluded.json).',
             'The selected releases contain no available Deepin, KDE Neon, or Bianbu arm64 profile.',
             'Desktop availability confirms catalog support. Package installation and hardware sessions require image builds.', '']
    files[ROOT / 'docs/PROFILES.md'] = '\n'.join(rows)
    for path, expected in files.items():
        if check:
            if not path.exists() or path.read_text() != expected:
                raise RuntimeError(f'Generated file differs: {path.relative_to(ROOT)}')
        else:
            path.write_text(expected)
    print(json.dumps({'profiles': len(profiles), 'desktops': sum(bool(p['desktop']) for p in profiles),
                      'servers': sum(not p['desktop'] for p in profiles), 'excluded': len(excluded)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    generate(parser.parse_args().check)
