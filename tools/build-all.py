#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('builder', type=pathlib.Path)
parser.add_argument('--tier', choices=['minimal', 'mid', 'full'], default='mid')
parser.add_argument('--distribution', choices=['ubuntu', 'debian'])
parser.add_argument('--dry-run', action='store_true')
a = parser.parse_args()
for profile in json.loads((root / 'profiles.json').read_text()):
    if a.distribution and profile['distribution'] != a.distribution:
        continue
    command = [sys.executable, str(root / 'tools/build.py'), str(a.builder), profile['id']]
    if profile['desktop']:
        command += ['--tier', a.tier]
    if a.dry_run:
        print(' '.join(command))
    else:
        subprocess.run(command, check=True)
