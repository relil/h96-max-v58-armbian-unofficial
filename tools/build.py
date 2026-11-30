#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys

from install import ROOT, payload, digest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('builder', type=pathlib.Path)
    parser.add_argument('profile')
    parser.add_argument('--target', choices=['image', 'kernel', 'uboot'], default='image')
    parser.add_argument('--tier', choices=['minimal', 'mid', 'full'])
    parser.add_argument('--gpu-overclock', action='store_true')
    parser.add_argument('--libmali-kernel', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    a, extra = parser.parse_known_args()
    for value in extra:
        if not re.fullmatch(r'[A-Z][A-Z0-9_]*=.*', value):
            parser.error('Extra arguments must use NAME=VALUE.')
        if re.search('proxy|password|token|secret', value.split('=', 1)[0], re.I):
            parser.error('Pass credentials through the environment, not command arguments.')
    profiles = json.loads((ROOT / 'profiles.json').read_text())
    name = a.profile if a.profile.startswith('h96-v58-') else 'h96-v58-' + a.profile
    matches = [p for p in profiles if p['id'] == name]
    if not matches:
        parser.error('Unknown profile. Read docs/PROFILES.md.')
    profile = matches[0]
    if a.tier and not profile['desktop']:
        parser.error('Server profiles do not accept a desktop tier.')
    if a.libmali_kernel and a.target != 'kernel':
        parser.error('The libmali option builds kernel packages only.')
    builder = a.builder.resolve()
    marker = builder / 'userpatches/h96-installation.json'
    if not marker.exists():
        parser.error('Install the support repository into the builder first.')
    installed = json.loads(marker.read_text())
    if installed['files'] != payload():
        parser.error('The installed payload differs. Run install.sh again.')
    for relative, expected in dict(installed['files'], **installed['builder_files']).items():
        if digest(builder / relative) != expected:
            parser.error('An installed file differs: ' + relative)
    revision = subprocess.check_output(['git', '-C', str(builder), 'rev-parse', 'HEAD'], text=True).strip()
    if revision != installed['builder_commit']:
        parser.error('The builder revision differs from the installation record.')
    command = ['./compile.sh', 'build' if a.target == 'image' else a.target, profile['id'], 'PREFER_DOCKER=yes']
    if a.tier:
        command.append('DESKTOP_TIER=' + a.tier)
    if a.gpu_overclock:
        command.append('H96_GPU_OVERCLOCK=yes')
    if a.libmali_kernel:
        command += ['H96_LIBMALI_KERNEL=yes', 'ARTIFACT_IGNORE_CACHE=yes']
    command += extra
    record = {'profile': profile, 'target': a.target, 'builder_commit': revision,
              'command': command, 'libmali_kernel': a.libmali_kernel,
              'support_commit': subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
              'gpu_overclock': a.gpu_overclock, 'payload': installed['files']}
    if a.dry_run:
        print(json.dumps(record, indent=2))
        return
    directory = builder / 'output/h96-build-records'
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    record['started_utc'] = stamp
    status = subprocess.run(command, cwd=builder).returncode
    record['exit_code'] = status
    (directory / f'{profile["id"]}-{a.target}-{stamp}.json').write_text(json.dumps(record, indent=2) + '\n')
    sys.exit(status)


if __name__ == '__main__':
    main()
