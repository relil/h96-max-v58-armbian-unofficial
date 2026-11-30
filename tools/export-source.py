#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import gzip
import io
import json
import pathlib
import subprocess
import tarfile

parser = argparse.ArgumentParser()
parser.add_argument('tree', type=pathlib.Path)
parser.add_argument('output', type=pathlib.Path)
parser.add_argument('--label', required=True)
a = parser.parse_args()
root = a.tree.resolve()
git = ['git', '-c', 'safe.directory=' + str(root), '-C', str(root)]
tracked = subprocess.check_output(git + ['ls-files', '-z']).split(b'\0')
others = subprocess.check_output(git + ['ls-files', '--others', '--exclude-standard', '-z']).split(b'\0')
files = sorted(set(path.decode() for path in tracked + others if path))
files = [name for name in files if not name.startswith(('binman-fake/', 'debian/'))]
if (root / '.config').exists():
    files.append('.config')
revision = subprocess.check_output(git + ['rev-parse', 'HEAD'], text=True).strip()
a.output.parent.mkdir(parents=True, exist_ok=True)
if a.output.exists():
    raise SystemExit('The source archive already exists. Select a new output path.')
with a.output.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0, compresslevel=6) as gz:
    with tarfile.open(fileobj=gz, mode='w|') as archive:
        for name in sorted(set(files)):
            path = root / name
            if path.is_file() or path.is_symlink():
                archive.add(path, arcname=a.label + '/' + name, recursive=False)
        info = json.dumps({'base_revision': revision, 'includes_working_changes': True,
                           'label': a.label, 'tracked_files': len(tracked) - 1}, indent=2).encode()
        entry = tarfile.TarInfo(a.label + '/H96-SOURCE.json')
        entry.size = len(info)
        archive.addfile(entry, io.BytesIO(info))
print(json.dumps({'archive': a.output.name, 'base_revision': revision, 'files': len(files)}))
