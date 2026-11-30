#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import hashlib
import json
import pathlib
import subprocess
import tarfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--report', type=pathlib.Path)
a = parser.parse_args()
packages = []
for file in sorted((ROOT / 'dist/debs').glob('*.deb')):
    arch = subprocess.check_output(['dpkg-deb', '-f', str(file), 'Architecture'], text=True).strip()
    assert arch in ['all', 'arm64'], (file.name, arch)
    name = subprocess.check_output(['dpkg-deb', '-f', str(file), 'Package'], text=True).strip()
    packages.append({'package': name, 'architecture': arch, 'result': 'PASS'})
panvk = next((ROOT / 'dist/debs').glob('h96-panvk-experimental_*.deb'))
process = subprocess.Popen(['dpkg-deb', '--fsys-tarfile', str(panvk)], stdout=subprocess.PIPE)
hashes = {}
with tarfile.open(fileobj=process.stdout, mode='r|') as archive:
    for entry in archive:
        if entry.name.endswith('/libvulkan_panfrost.so'):
            hashes['driver'] = hashlib.sha256(archive.extractfile(entry).read()).hexdigest()
        if entry.name.endswith('/panvk_h96_icd.aarch64.json'):
            icd = json.loads(archive.extractfile(entry).read())
            assert icd['ICD']['library_path'] == '/opt/panvk-h96/lib/aarch64-linux-gnu/libvulkan_panfrost.so'
process.stdout.close()
assert process.wait() == 0
lock = json.loads((ROOT / 'experiments/panvk/sources.lock.json').read_text())
assert hashes['driver'] == lock['tested_library_sha256']
result = {'result': 'PASS', 'packages': packages, 'panvk_matches_tested_driver': True,
          'installed_on_device': False}
print(json.dumps({'result': 'PASS', 'packages': len(packages), 'panvk_matches_tested_driver': True}))
if a.report:
    a.report.write_text(json.dumps(result, indent=2) + '\n')
