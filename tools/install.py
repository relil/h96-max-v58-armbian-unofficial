#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def payload():
    return {str(p.relative_to(ROOT / 'payload')): digest(p)
            for p in sorted((ROOT / 'payload').rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('builder', type=pathlib.Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    builder = args.builder.resolve()
    lock = json.loads((ROOT / 'sources.lock.json').read_text())
    revision = subprocess.check_output(['git', '-C', str(builder), 'rev-parse', 'HEAD'], text=True).strip()
    if revision != lock['builder']['commit']:
        raise RuntimeError('Builder revision differs. Check out ' + lock['builder']['commit'] + ' in a fresh clone.')
    for name in ['0001-h96-v58-enable-hdmi-audio.patch', '0001-h96-v58-enable-npu.patch']:
        if (builder / 'userpatches/kernel/archive/rockchip64-7.3' / name).exists():
            raise RuntimeError(f'Conflicting legacy patch exists: {name}. Use a fresh builder clone.')
    pending = []
    for patch in sorted((ROOT / 'builder-patches').glob('*.patch')):
        git = ['git', '-C', str(builder), 'apply']
        if subprocess.run(git + ['--reverse', '--check', str(patch)], capture_output=True).returncode == 0:
            continue
        subprocess.run(git + ['--check', str(patch)], check=True)
        pending.append(patch)
    files = payload()
    marker = builder / 'userpatches/h96-installation.json'
    previous = json.loads(marker.read_text())['files'] if marker.is_file() else {}
    retired = sorted(set(previous) - set(files))
    for relative in retired:
        path = builder / relative
        if not path.resolve().is_relative_to(builder) or path.is_symlink():
            raise RuntimeError('Invalid retired payload path: ' + relative)
        if path.exists() and digest(path) != previous[relative]:
            raise RuntimeError('Retired payload file has local changes: ' + relative)
    if args.dry_run:
        print(json.dumps({'builder_revision': revision, 'payload_files': len(files),
                          'builder_patches': len(pending), 'retired_files': retired}))
        return
    backup = builder / 'userpatches/.h96-backup' / str(time.time_ns())

    def preserve(path):
        if path.exists() or path.is_symlink():
            dest = backup / path.relative_to(builder)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest, follow_symlinks=False)

    for patch in pending:
        for line in patch.read_text().splitlines():
            if line.startswith('+++ b/'):
                preserve(builder / line[6:])
        subprocess.run(['git', '-C', str(builder), 'apply', str(patch)], check=True)
    for relative in retired:
        path = builder / relative
        if path.exists():
            dest = backup / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            path.rename(dest)
    for relative, expected in files.items():
        src = ROOT / 'payload' / relative
        dest = builder / relative
        if dest.is_file() and not dest.is_symlink() and digest(dest) == expected:
            continue
        preserve(dest)
        if dest.is_symlink():
            raise RuntimeError(f'Payload destination is a symlink: {relative}')
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    preserve(marker)
    marker.write_text(json.dumps({'repository': (ROOT / 'REPOSITORY').read_text().strip(),
                                 'builder_commit': revision, 'files': files,
                                 'builder_files': {line[6:]: digest(builder / line[6:])
                                                   for patch in (ROOT / 'builder-patches').glob('*.patch')
                                                   for line in patch.read_text().splitlines() if line.startswith('+++ b/')}}, indent=2) + '\n')
    print(f'Installed {len(files)} files. Existing files remain in userpatches/.h96-backup/.')


if __name__ == '__main__':
    main()
