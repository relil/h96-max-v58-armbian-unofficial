#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import pathlib
from packages import copy_artifact

parser = argparse.ArgumentParser()
parser.add_argument('builder', type=pathlib.Path)
parser.add_argument('--output', type=pathlib.Path, default=pathlib.Path('dist'))
parser.add_argument('--images', action='store_true')
parser.add_argument('--prefix', default='')
a = parser.parse_args()
count = 0
for relative, dest, pattern in [('debs', 'debs', '*.deb'), ('h96-build-records', 'metadata', '*.json')]:
    for file in sorted((a.builder / 'output' / relative).glob(pattern)):
        copy_artifact(file, a.output / dest / ((a.prefix + '--' if a.prefix else '') + file.name))
        count += 1
if a.images:
    for file in sorted((a.builder / 'output/images').rglob('*.img.xz')):
        copy_artifact(file, a.output / 'images' / file.name)
        count += 1
print('Staged files:', count)
