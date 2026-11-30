#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import ast
import hashlib
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import time

from profiles import ROOT, inventory, content


def sources():
    result = []
    for base, directories, files in os.walk(ROOT):
        directories[:] = [d for d in directories if d not in ['.git', 'work', 'dist', 'artifacts', '__pycache__']]
        for name in files:
            result.append(pathlib.Path(base) / name)
    return sorted(result)


def validate():
    files = sources()
    shell = []
    for path in files:
        if path.suffix == '.json':
            json.loads(path.read_text())
        if path.suffix == '.py' or path.name in ['h96-front-panel-clock', 'h96-boot-led', 'h96-gpu-overclock', 'h96-gpu-mode', 'h96-ir', 'h96-hardware']:
            ast.parse(path.read_text(), filename=str(path))
        if path.suffix in ['.sh', '.conf'] or path.name in ['h96-panvk', 'h96-libmali']:
            if path.name != 'linux-rockchip64-edge.config':
                shell.append(path)
                subprocess.run(['bash', '-n', str(path)], check=True)
        if path.suffix in ['.yml', '.yaml']:
            import yaml
            yaml.safe_load(path.read_text())
        data = path.read_bytes()
        if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', data):
            raise RuntimeError('Private key marker appears in ' + str(path.relative_to(ROOT)))
        if re.search(rb'https?://[^\s/\x22\x27:]+:[^\s/\x22\x27@]+@', data):
            raise RuntimeError('A URL contains credentials: ' + str(path.relative_to(ROOT)))
        if re.search(rb'192\.168\.[0-9]+\.[0-9]+', data):
            raise RuntimeError('A device address appears in ' + str(path.relative_to(ROOT)))
    subprocess.run([sys.executable, str(ROOT / 'tools/profiles.py'), '--check'], check=True)
    subprocess.run([sys.executable, str(ROOT / 'tools/ir_keymaps.py'), 'generate', '--check'], check=True,
                   stdout=subprocess.DEVNULL)
    if shutil.which('shellcheck'):
        fragments = [p for p in shell if p.suffix == '.conf']
        scripts = [p for p in shell if p.suffix != '.conf']
        for options, paths in [([], scripts), (['--shell=bash'], fragments)]:
            if paths:
                subprocess.run(['shellcheck', '-S', 'error', '-e', 'SC1091', *options, *map(str, paths)], check=True)
    profiles, _ = inventory()
    assert json.loads((ROOT / 'profiles.json').read_text()) == profiles
    desktop_checks = 0
    for profile in profiles:
        conf = ROOT / 'payload/userpatches' / ('config-' + profile['id'] + '.conf')
        assert conf.read_text() == content(profile)
        script = '''source "$1"
for name in BOARD BRANCH RELEASE BUILD_DESKTOP BUILD_MINIMAL DESKTOP_ENVIRONMENT DESKTOP_TIER BSPFREEZE ARMBIAN_FIRMWARE_BRANCH; do
    printf '%s=%s\\n' "$name" "${!name-}"
done
'''
        env = dict(os.environ, USERPATCHES_PATH=str(ROOT / 'payload/userpatches'))
        values = subprocess.check_output(['bash', '-c', script, 'profile', str(conf)], env=env, text=True)
        values = dict(line.split('=', 1) for line in values.splitlines())
        assert values['BOARD'] == 'h96-max-v58' and values['BRANCH'] == 'edge'
        assert values['BSPFREEZE'] == 'yes'
        assert values['RELEASE'] == profile['release']
        assert values['BUILD_DESKTOP'] == ('yes' if profile['desktop'] else 'no')
        assert values['BUILD_MINIMAL'] == ('yes' if profile['minimal'] else 'no')
        if profile['desktop']:
            for tier in profile['tiers']:
                output = subprocess.check_output([sys.executable, str(ROOT / 'catalog/parse_desktop_yaml.py'),
                                                  str(ROOT / 'catalog/yaml'), profile['desktop'], profile['release'],
                                                  'arm64', '--tier', tier], text=True)
                lines = {k: shlex.split(v)[0] if shlex.split(v) else ''
                         for k, v in (line.split('=', 1) for line in output.splitlines() if '=' in line)}
                assert lines['DESKTOP_AVAILABLE'] == 'yes'
                assert lines['DESKTOP_PACKAGES']
                desktop_checks += 1
    patch = ROOT / 'payload/userpatches/kernel/archive/rockchip64-7.3/zzz-h96-v58-board-support.patch'
    patch_text = patch.read_text()
    for path in (ROOT / 'board/dts').glob('*.dtsi'):
        name = '+++ b/arch/arm64/boot/dts/rockchip/' + path.name + '\n'
        section = patch_text.split(name, 1)[1].split('--- /dev/null\n', 1)[0]
        added = ''.join(line[1:] for line in section.splitlines(True) if line.startswith('+'))
        assert added == path.read_text(), path.name
    lock = json.loads((ROOT / 'experiments/panvk/sources.lock.json').read_text())
    assert hashlib.sha256((ROOT / 'experiments/panvk/features.patch').read_bytes()).hexdigest() == lock['patch_sha256']
    units = ROOT / 'work' / f'unit-check-{time.time_ns()}'
    units.mkdir(parents=True)
    rootfs = ROOT / 'payload/userpatches/overlay/h96/rootfs'
    for path in (rootfs / 'etc/systemd/system').glob('*.service'):
        text = path.read_text()
        text = text.replace('ExecStart=/usr/sbin/', 'ExecStart=' + str(rootfs / 'usr/sbin') + '/')
        text = text.replace('ExecCondition=/usr/sbin/', 'ExecCondition=' + str(rootfs / 'usr/sbin') + '/')
        (units / path.name).write_text(text)
    if shutil.which('systemd-analyze'):
        subprocess.run(['systemd-analyze', 'verify', *map(str, units.glob('*.service'))], check=True)
    result = {'result': 'PASS', 'source_files': len(files), 'profiles': len(profiles),
              'desktop_tier_checks': desktop_checks, 'server_profiles': sum(not p['desktop'] for p in profiles),
              'images_built': 0, 'hardware_boot_test': False}
    print(json.dumps(result, indent=2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=pathlib.Path)
    args = parser.parse_args()
    result = validate()
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, indent=2) + '\n')
