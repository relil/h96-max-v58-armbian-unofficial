#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import json
import os
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('builder', type=pathlib.Path)
parser.add_argument('--report', type=pathlib.Path)
a = parser.parse_args()
builder = a.builder.resolve()
profiles = json.loads((ROOT / 'profiles.json').read_text())
checks = []
work = ROOT / 'work/builder-check'
work.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, CONFIG_DEFS_ONLY='yes', OFFLINE_WORK='yes')
for index, profile in enumerate(profiles):
    log = work / (profile['id'] + '.log')
    with log.open('w') as stderr:
        process = subprocess.run(['./compile.sh', 'config-dump', profile['id'], 'PREFER_DOCKER=no'],
                                 cwd=builder, env=env, text=True, stdout=subprocess.PIPE, stderr=stderr, timeout=120)
    if process.returncode:
        raise RuntimeError('Armbian configuration fails: ' + profile['id'] + '. Read the private work log.')
    data = json.loads(process.stdout)
    assert data['KERNELBRANCH'] == 'tag:v7.3.6'
    assert data['BOOTBRANCH'] == 'tag:v2026.10'
    assert data['KERNELPATCHDIR'] == 'archive/rockchip64-7.3'
    assert data['LINUXFAMILY'] == 'rockchip64'
    checks.append({'profile': profile['id'], 'result': 'PASS'})
    print(f'{index + 1}/{len(profiles)} {profile["id"]}', flush=True)
with (work / 'libmali.log').open('w') as stderr:
    process = subprocess.run(['./compile.sh', 'config-dump', 'h96-v58-debian-trixie-server',
                              'H96_LIBMALI_KERNEL=yes', 'PREFER_DOCKER=no'],
                             cwd=builder, env=env, text=True, stdout=subprocess.PIPE, stderr=stderr, timeout=120)
assert process.returncode == 0, 'Libmali kernel configuration fails.'
data = json.loads(process.stdout)
assert data['LINUXFAMILY'] == 'rockchip64-libmali', data['LINUXFAMILY']
assert data['KERNELPATCHDIR'] == 'archive/rockchip64-7.3 h96-libmali-7.3'
result = {'result': 'PASS', 'profiles': checks, 'libmali_family': data['LINUXFAMILY'],
          'images_built': 0, 'kernel_binaries_built': 0}
print(json.dumps({'result': 'PASS', 'profiles': len(checks), 'libmali_family': data['LINUXFAMILY']}))
if a.report:
    a.report.write_text(json.dumps(result, indent=2) + '\n')
