#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import gzip
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import tarfile
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
EPOCH = int(os.environ.get('SOURCE_DATE_EPOCH', '1795996800'))


def sha(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def copy_artifact(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if sha(source) != sha(dest):
            raise RuntimeError(f'Artifact already exists with another checksum: {dest.name}')
    else:
        shutil.copy2(source, dest)


def source_archive(source, dest):
    source = pathlib.Path(source).resolve()
    status = subprocess.check_output(['git', '-C', str(source), 'status', '--porcelain'], text=True)
    if status:
        raise RuntimeError('The source tree has local changes. Commit the intended source before packaging.')
    tree = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD^{tree}'], text=True).strip()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        with dest.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=EPOCH, compresslevel=6) as compressed:
            process = subprocess.Popen(['git', '-C', str(source), 'archive', '--format=tar', '--prefix=h96-panvk-source/', tree], stdout=subprocess.PIPE)
            shutil.copyfileobj(process.stdout, compressed)
            process.stdout.close()
            if process.wait() != 0:
                raise RuntimeError('Source archive creation fails.')
    return {'file': dest.name, 'sha256': sha(dest), 'git_tree': tree}


def build(name, version, arch, source, dependencies, description, out, docs=None, maintainers=False):
    stage = ROOT / 'work' / f'{name}-{time.time_ns()}'
    shutil.copytree(source, stage, symlinks=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    control = stage / 'DEBIAN'
    control.mkdir()
    (control / 'control').write_text(
        f'Package: {name}\nVersion: {version}\nArchitecture: {arch}\nSection: misc\nPriority: optional\n'
        'Maintainer: H96 Max V58 contributors <noreply@users.noreply.github.com>\n'
        f'Depends: {dependencies}\nDescription: {description}\n')
    conffiles = [str('/' / p.relative_to(stage)) for p in stage.rglob('*') if p.is_file() and p.relative_to(stage).parts[0] == 'etc']
    if conffiles:
        (control / 'conffiles').write_text('\n'.join(sorted(conffiles)) + '\n')
    docdir = stage / 'usr/share/doc' / name
    docdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'LICENSE', docdir / 'copyright')
    for filename, data in (docs or {}).items():
        (docdir / filename).write_text(data)
    if maintainers:
        (control / 'postinst').write_text('''#!/bin/sh
set -e
if [ "$1" = configure ]; then
    /usr/sbin/h96-hardware install-overlays
    deb-systemd-helper enable h96-front-panel.service h96-boot-led.service >/dev/null
    if [ -d /run/systemd/system ]; then systemctl daemon-reload; fi
fi
''')
        (control / 'postinst').chmod(0o755)
    for p in stage.rglob('*'):
        if not p.is_symlink():
            os.utime(p, (EPOCH, EPOCH))
    temporary = stage.parent / f'{name}_{version}_{arch}.{time.time_ns()}.deb'
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(EPOCH))
    subprocess.run(['dpkg-deb', '--root-owner-group', '-Zxz', '-z6', '--build', str(stage), str(temporary)], check=True, env=env)
    dest = out / 'debs' / f'{name}_{version}_{arch}.deb'
    copy_artifact(temporary, dest)
    return {'file': dest.name, 'package': name, 'version': version, 'architecture': arch, 'sha256': sha(dest)}


def upstream_assets(directory, fetch, out, lockfile='assets.lock.json'):
    assets = json.loads((ROOT / 'experiments/libmali' / lockfile).read_text())
    results = []
    for asset in assets:
        source = directory / asset['file']
        if not source.exists() and fetch:
            directory.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(asset['url'], timeout=120) as response, source.open('wb') as target:
                shutil.copyfileobj(response, target)
        if not source.exists():
            raise RuntimeError(f'Missing upstream package: {asset["file"]}. Supply --upstream-dir or --fetch.')
        if sha(source) != asset['sha256']:
            raise RuntimeError(f'Upstream package checksum differs: {asset["file"]}')
        dest = out / 'debs' / asset['file']
        copy_artifact(source, dest)
        results.append(dict(asset, redistribution='Unmodified upstream package; original licences remain inside.'))
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('kind', choices=['support', 'panvk', 'libmali', 'libmali-desktop'])
    parser.add_argument('--output', type=pathlib.Path, default=ROOT / 'dist')
    parser.add_argument('--library', type=pathlib.Path)
    parser.add_argument('--source', type=pathlib.Path)
    parser.add_argument('--upstream-dir', type=pathlib.Path, default=ROOT / 'work/downloads')
    parser.add_argument('--fetch', action='store_true')
    args = parser.parse_args()
    out = args.output.resolve()
    metadata = out / 'metadata'
    metadata.mkdir(parents=True, exist_ok=True)
    if args.kind == 'support':
        result = build('h96-board-support', '1.1.0', 'all', ROOT / 'payload/userpatches/overlay/h96/rootfs',
                       'python3, python3-gi, gir1.2-glib-2.0, kmod, device-tree-compiler, init-system-helpers, ir-keytable, v4l-utils',
                       'Device overlays and board services for H96 Max V58', out, maintainers=True)
    elif args.kind == 'panvk':
        if not args.library or not args.source:
            parser.error('PanVK packaging requires --library and --source.')
        library = args.library.resolve()
        with library.open('rb') as f:
            header = f.read(64)
        if header[:4] != b'\x7fELF' or int.from_bytes(header[18:20], 'little') != 183:
            raise RuntimeError('The PanVK library is not an ARM64 ELF file.')
        staging = ROOT / 'work' / f'panvk-input-{time.time_ns()}'
        shutil.copytree(ROOT / 'experiments/panvk/rootfs', staging)
        lib = staging / 'opt/panvk-h96/lib/aarch64-linux-gnu/libvulkan_panfrost.so'
        lib.parent.mkdir(parents=True)
        shutil.copy2(library, lib)
        manifest = staging / 'opt/panvk-h96/share/vulkan/icd.d/panvk_h96_icd.aarch64.json'
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({'file_format_version': '1.0.1', 'ICD': {'api_version': '1.4.363',
                                         'library_path': '/opt/panvk-h96/lib/aarch64-linux-gnu/libvulkan_panfrost.so'}}, indent=2) + '\n')
        source = source_archive(args.source, out / 'sources/h96-panvk-26.3.0-rc3-hi20-source.tar.gz')
        lock = json.loads((ROOT / 'experiments/panvk/sources.lock.json').read_text())
        source['library_sha256'] = sha(library)
        source['matches_tested_library'] = source['library_sha256'] == lock['tested_library_sha256']
        licenses = staging / 'usr/share/doc/h96-panvk-experimental/licenses'
        shutil.copytree(args.source / 'licenses', licenses)
        result = build('h96-panvk-experimental', '26.3.0~rc3.lowmem+hi20.1', 'arm64', staging,
                       'libc6 (>= 2.38), libdrm2 (>= 2.4.124), libstdc++6, libgcc-s1, zlib1g, libzstd1, '
                       'libwayland-client0, libxcb1, libx11-xcb1, libxcb-dri3-0, libxcb-present0, libxcb-xfixes0, '
                       'libxcb-sync1, libxcb-randr0, libxcb-shm0, libxshmfence1, libxcb-keysyms1, libexpat1',
                       'Experimental PanVK feature emulation for RK3588 Panthor', out,
                       {'copyright': (ROOT / 'experiments/panvk/mesa-licence.txt').read_text(),
                        'wrapper-license': (ROOT / 'LICENSE').read_text(),
                        'NOTICE': (ROOT / 'experiments/panvk/NOTICE').read_text(),
                        'sources.json': json.dumps({'upstream': lock, 'source': source}, indent=2) + '\n'})
        result['source'] = source
    elif args.kind == 'libmali-desktop':
        upstream = upstream_assets(args.upstream_dir.resolve(), args.fetch, out, 'desktop-assets.lock.json')
        dependencies = ['h96-libmali-experimental (= 1.0.0)']
        for item in upstream:
            file = out / 'debs' / item['file']
            package = subprocess.check_output(['dpkg-deb', '-f', str(file), 'Package'], text=True).strip()
            version = subprocess.check_output(['dpkg-deb', '-f', str(file), 'Version'], text=True).strip()
            dependencies.append(package + ' (= ' + version + ')')
        empty = ROOT / 'work' / ('desktop-meta-' + str(time.time_ns()))
        empty.mkdir(parents=True)
        result = build('h96-libmali-desktop-experimental', '1.0.0', 'all', empty, ', '.join(dependencies),
                       'Tested Mesa and Xwayland package selection for Ubuntu Resolute libmali', out)
        result['upstream_assets'] = upstream
        result['distribution'] = 'Ubuntu 26.04 Resolute only'
    else:
        upstream = upstream_assets(args.upstream_dir.resolve(), args.fetch, out)
        result = build('h96-libmali-experimental', '1.0.0', 'all', ROOT / 'experiments/libmali/rootfs',
                       'python3, kmod, initramfs-tools, libmali-valhall-g610-g29p1 (= 1.10-1+rk2), '
                       'mali-valhall-g610-dkms (= 1.0.1)',
                       'Explicit libmali launch and boot selection for H96 Max V58', out,
                       {'upstream-copyright': (ROOT / 'experiments/libmali/upstream-copyright').read_text()})
        result['upstream_assets'] = upstream
        result['kernel_required'] = 'Build with H96_LIBMALI_KERNEL=yes. Install the matching kernel and headers before the DKMS package.'
    (metadata / f'{args.kind}.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
