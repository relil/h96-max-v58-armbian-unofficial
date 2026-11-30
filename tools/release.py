#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import gzip
import hashlib
import json
import pathlib
import re
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIMIT = 1900 * 1024 * 1024


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def experiment_assets():
    selected = []

    def include(directory, item, category):
        if pathlib.Path(item['file']).name != item['file']:
            raise RuntimeError('Invalid experiment filename.')
        path = ROOT / 'dist' / directory / item['file']
        if not path.is_file() or sha(path) != item['sha256']:
            raise RuntimeError('Experiment file is missing or differs: ' + item['file'])
        selected.append((path, category))

    for kind in ['panvk', 'libmali', 'libmali-desktop']:
        path = ROOT / 'dist/metadata' / (kind + '.json')
        metadata = json.loads(path.read_text())
        include('debs', metadata, 'experiment-package')
        if kind == 'panvk':
            include('sources', metadata['source'], 'corresponding-source')
        selected.append((path, 'provenance'))
    for lock in ['assets.lock.json', 'desktop-assets.lock.json', 'desktop-sources.lock.json']:
        path = ROOT / 'experiments/libmali' / lock
        source = lock == 'desktop-sources.lock.json'
        for item in json.loads(path.read_text()):
            include('sources' if source else 'debs', item,
                    'corresponding-source' if source else 'experiment-package')
        selected.append((path, 'provenance'))
    return selected


def verify(bundle):
    manifest = json.loads((bundle / 'assets/MANIFEST.json').read_text())
    expected = set()
    for item in manifest['assets']:
        file = bundle / 'assets' / item['file']
        if pathlib.Path(item['file']).name != item['file'] or not file.is_file():
            raise RuntimeError('Invalid release asset: ' + item['file'])
        if file.stat().st_size >= 2 * 1024 ** 3 or sha(file) != item['sha256']:
            raise RuntimeError('Asset checksum or size differs: ' + item['file'])
        expected.add(item['file'])
    expected |= {'MANIFEST.json', 'SHA256SUMS'}
    actual = {p.name for p in (bundle / 'assets').iterdir() if p.is_file()}
    if actual != expected:
        raise RuntimeError('Release files differ from the manifest.')
    sums = (bundle / 'assets/SHA256SUMS').read_text().splitlines()
    if len(sums) != len(actual) - 1:
        raise RuntimeError('Checksum list is incomplete.')
    for line in sums:
        checksum, name = line.split('  ', 1)
        if pathlib.Path(name).name != name or sha(bundle / 'assets' / name) != checksum:
            raise RuntimeError('Checksum list differs: ' + name)
    print(json.dumps({'result': 'PASS', 'assets': len(manifest['assets']), 'label': manifest['label']}))
    return manifest


def prepare(a):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', a.label):
        raise RuntimeError('Use a simple release label.')
    experiments = getattr(a, 'experiments_only', False)
    if experiments and (a.builder or a.historical or a.images or a.file):
        raise RuntimeError('The experiments-only option cannot include builder files or additional files.')
    revision = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
    if subprocess.check_output(['git', '-C', str(ROOT), 'status', '--porcelain'], text=True).strip():
        raise RuntimeError('Commit repository changes before preparing a release.')
    bundle = a.output.resolve() if a.output else ROOT / 'dist/releases' / a.label
    assets = bundle / 'assets'
    if assets.exists() and any(assets.iterdir()):
        raise RuntimeError('The release directory contains files. Select a new output directory.')
    assets.mkdir(parents=True, exist_ok=True)
    entries = []
    originals = []
    seen = {}

    def add(source, category):
        source = source.resolve()
        checksum = sha(source)
        name = source.name.replace('~', '.')
        if name in seen:
            if seen[name] == checksum:
                return
            name = pathlib.Path(name).stem + '.' + checksum[:12] + source.suffix
        seen[name] = checksum
        if source.stat().st_size > LIMIT:
            parts = []
            with source.open('rb') as f:
                index = 1
                while True:
                    block = f.read(min(LIMIT, 16 * 1024 * 1024))
                    if not block:
                        break
                    part = assets / f'{name}.part{index:03d}'
                    written = len(block)
                    with part.open('wb') as target:
                        target.write(block)
                        while written < LIMIT:
                            block = f.read(min(LIMIT - written, 16 * 1024 * 1024))
                            if not block:
                                break
                            target.write(block)
                            written += len(block)
                    entries.append({'file': part.name, 'category': category, 'bytes': written, 'sha256': sha(part)})
                    parts.append(part.name)
                    index += 1
            original = {'file': name, 'sha256': checksum, 'parts': parts}
            if name != source.name:
                original['original_file'] = source.name
            originals.append(original)
        else:
            dest = assets / name
            shutil.copy2(source, dest)
            item = {'file': name, 'category': category, 'bytes': dest.stat().st_size, 'sha256': checksum}
            if name != source.name:
                item['original_file'] = source.name
            if name.endswith('.deb'):
                fields = subprocess.check_output(['dpkg-deb', '-f', str(dest), 'Package', 'Version', 'Architecture'], text=True)
                item['control'] = dict(line.split(': ', 1) for line in fields.strip().splitlines())
            entries.append(item)

    if experiments:
        for source, category in experiment_assets():
            add(source, category)
    else:
        for directory, category in [('debs', 'experiment-package'), ('sources', 'corresponding-source'), ('images', 'image'), ('metadata', 'provenance')]:
            for source in sorted((ROOT / 'dist' / directory).glob('*')):
                if source.is_file():
                    add(source, category)
    if a.builder:
        builder = a.builder.resolve()
        if not a.historical and not (builder / 'userpatches/h96-installation.json').exists():
            raise RuntimeError('The builder lacks the installation record. Use --historical for old artifacts.')
        for source in sorted((builder / 'output/debs').glob('*.deb')):
            add(source, 'historical-builder-package' if a.historical else 'builder-package')
        if a.images:
            for source in sorted((builder / 'output/images').rglob('*.img.xz')):
                add(source, 'historical-image' if a.historical else 'image')
        for source in sorted((builder / 'output/h96-build-records').glob('*.json')):
            add(source, 'build-record')
    for source in a.file:
        add(source, 'additional-source')
    code = bundle / 'h96-support-source.tar.gz'
    with code.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as compressed:
        process = subprocess.Popen(['git', '-C', str(ROOT), 'archive', '--format=tar', '--prefix=h96-support/', revision], stdout=subprocess.PIPE)
        shutil.copyfileobj(process.stdout, compressed)
        process.stdout.close()
        if process.wait() != 0:
            raise RuntimeError('Repository archive creation fails.')
    add(code, 'repository-source')
    notes = bundle / 'RELEASE-NOTES.md'
    notes.write_text('''# Experimental graphics packages for H96 Max V58

Tested hardware: H96 Max V58, RK3588, Mali-G610.

- Alternative PanVK: the preserved driver matches the driver tested on the device.
- libmali: the vendor driver, kbase DKMS, and launch helpers.
- Desktop experiment: modified Mesa 27, Xwayland, and the package selection helper.

PanVK uses Panthor and requires glibc 2.38 and libdrm 2.4.124 or newer.
The libmali desktop packages target Ubuntu 26.04 Resolute.
libmali requires a separate compatible kernel. Build that kernel before installing the DKMS package.
The new libmali kernel family awaits a complete build and boot test.
Select one graphics experiment. Do not install all packages together.

Read [installation instructions](https://github.com/relil/h96-max-v58-armbian-unofficial/blob/main/docs/GRAPHICS.md).
The release contains source archives, provenance, and original third-party licences.
Verify downloads with `sha256sum -c SHA256SUMS`.

This prerelease contains no kernels, bootloaders, firmware packages, or disk images.
''' if experiments else '''# H96 Max V58 unofficial build files

The repository provides 46 profiles: 38 desktop profiles and eight server profiles.
Desktop tiers include minimal, mid, and full.
Desktop image builds and boot checks remain maintainer-managed.

PanVK contains the preserved driver tested on H96 Max V58.
The libmali packages remain experimental and require the matching kernel.
The release includes corresponding source archives and original third-party licences.

Historical builder packages predate the current HDMI audio and front panel configuration.
The manifest marks historical packages explicitly.
No new image builds or complete image boot tests accompany this preparation.

Verify downloads with SHA256SUMS.
For split assets, concatenate parts in filename order before extraction.
The manifest records the complete file checksum.
''')
    add(notes, 'release-notes')
    manifest = {'repository': (ROOT / 'REPOSITORY').read_text().strip(), 'label': a.label,
                'scope': 'graphics-experiments' if experiments else 'build-artifacts',
                'support_revision': revision, 'sources': json.loads((ROOT / 'sources.lock.json').read_text()),
                'assets': entries, 'split_files': originals, 'hardware_scope': 'H96 Max V58 only; see docs/STATUS.md.'}
    (assets / 'MANIFEST.json').write_text(json.dumps(manifest, indent=2) + '\n')
    sums = [f'{sha(p)}  {p.name}' for p in sorted(assets.iterdir()) if p.is_file()]
    (assets / 'SHA256SUMS').write_text('\n'.join(sums) + '\n')
    verify(bundle)
    print('Prepared ' + str(bundle))


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('prepare')
    p.add_argument('label')
    p.add_argument('--builder', type=pathlib.Path)
    p.add_argument('--historical', action='store_true')
    p.add_argument('--images', action='store_true')
    p.add_argument('--file', action='append', type=pathlib.Path, default=[])
    p.add_argument('--output', type=pathlib.Path)
    p.add_argument('--experiments-only', action='store_true')
    p = commands.add_parser('import')
    p.add_argument('directory', type=pathlib.Path)
    p = commands.add_parser('verify')
    p.add_argument('bundle', type=pathlib.Path)
    p = commands.add_parser('draft')
    p.add_argument('bundle', type=pathlib.Path)
    a = parser.parse_args()
    if a.command == 'import':
        for directory in sorted(a.directory.iterdir()):
            if not directory.is_dir():
                continue
            for kind in ['debs', 'sources', 'metadata', 'images']:
                for source in (directory / kind).glob('*'):
                    if source.is_file():
                        target = ROOT / 'dist' / kind / source.name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        if target.exists() and sha(target) != sha(source):
                            raise RuntimeError('Imported artifact differs: ' + source.name)
                        if not target.exists():
                            shutil.copy2(source, target)
        print('Imported build artifacts.')
    elif a.command == 'prepare':
        prepare(a)
    else:
        m = verify(a.bundle)
        if a.command == 'draft':
            files = sorted((a.bundle / 'assets').iterdir())
            subprocess.run(['gh', 'release', 'create', m['label'], '--repo', m['repository'],
                            '--target', m['support_revision'], '--draft', '--title', m['label'],
                            '--notes-file', str(a.bundle / 'assets/RELEASE-NOTES.md'), *map(str, files)], check=True)


if __name__ == '__main__':
    main()
