#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import time

from fdt import properties

ROOT = Path(__file__).resolve().parents[1]
OVERLAYS = ROOT / 'payload/userpatches/overlay/h96/rootfs/usr/share/h96/overlays'
DEFAULTS = ['h96-hdmi-audio', 'h96-npu', 'h96-front-panel', 'h96-maskrom']


def check_features(dtb, disabled=()):
    props = properties(dtb)
    assert props[('/hdmi0-sound', 'status')] == b'okay\0'
    assert props[('/i2s@fddf0000', 'status')] == b'okay\0'
    reboot = '/syscon@fd588000/reboot-mode'
    assert props[(reboot, 'compatible')] == b'syscon-reboot-mode\0'
    assert props[(reboot, 'offset')] == struct.pack('>I', 0x80)
    assert props[(reboot, 'mode-normal')] == struct.pack('>I', 0x5242c300)
    assert props[(reboot, 'mode-maskrom')] == struct.pack('>I', 0xef08a53c)
    assert sum(k == 'compatible' and b'syscon-reboot-mode' in v for (n, k), v in props.items()) == 1
    cores = [node for (node, key), value in props.items() if key == 'compatible' and b'rknn-core' in value]
    assert len(cores) == 3, cores
    phandles = {struct.unpack('>I', v)[0]: n for (n, k), v in props.items() if k == 'phandle'}
    iommus = set()
    for node in cores:
        iommu = phandles[struct.unpack_from('>I', props[(node, 'iommus')])[0]]
        assert props[(iommu, 'status')] == b'okay\0'
        iommus.add(iommu)
        assert props[(node, 'status')] == b'okay\0'
        assert (node, 'npu-supply') in props and (node, 'sram-supply') in props
    for i in range(4):
        value = props[(f'/h96-front-panel-i2c/display@24/digits/digit@{i}', 'segments')]
        assert value == struct.pack('>14I', *[n for segment in range(7) for n in [i + 1, segment]])
    for bit, function in [(1, 'usb'), (2, 'pause'), (3, 'play'), (4, 'colon'), (5, 'lan'), (6, 'wlan')]:
        node = f'/h96-front-panel-i2c/display@24/leds/led@0,{bit}'
        assert props[(node, 'function')] == function.encode() + b'\0'
        assert props[(node, 'reg')] == struct.pack('>2I', 0, bit)
    ir = '/ir-receiver'
    assert props[(ir, 'compatible')] == b'gpio-ir-receiver\0'
    assert props.get((ir, 'status'), b'okay\0') == (b'disabled\0' if 'ir' in disabled else b'okay\0')
    gpio, pin, flags = struct.unpack('>3I', props[(ir, 'gpios')])
    assert phandles[gpio] == '/pinctrl/gpio@fd8a0000'
    assert (pin, flags) == (28, 1)
    ir_pin = phandles[struct.unpack('>I', props[(ir, 'pinctrl-0')])[0]]
    assert struct.unpack('>4I', props[(ir_pin, 'rockchip,pins')])[:3] == (0, 28, 0)
    assert props[('/pwm@fd8b0030', 'status')] == b'disabled\0'
    assert sum(k == 'compatible' and v == b'gpio-ir-receiver\0' for (n, k), v in props.items()) == 1
    assert len(iommus) == 3
    assert ('/h96-front-panel-i2c/display@24', 'fdhisi,ignore-nack') in props
    assert ('/h96-front-panel-i2c', 'pinctrl-0') in props
    assert props.get(('/h96-front-panel-i2c', 'status'), b'okay\0') == (b'disabled\0' if 'panel' in disabled else b'okay\0')
    if 'backlight' in disabled:
        assert props[('/leds/led', 'linux,default-trigger')] == b'none\0'
        assert props[('/leds/led', 'default-state')] == b'off\0'


def compile_base(kernel, work, dtc):
    for source in (kernel / 'arch/arm64/boot/dts/rockchip').glob('*.dtsi'):
        shutil.copy2(source, work / source.name)
    name = 'arch/arm64/boot/dts/rockchip/rk3588-h96-max-v58.dts'
    original = subprocess.check_output(
        ['git', '-c', 'safe.directory=' + str(kernel), '-C', str(kernel), 'show', 'HEAD:' + name])
    assert b'rk3588-h96-max-v58-local.dtsi' not in original
    source = work / 'rk3588-h96-max-v58.dts'
    source.write_bytes(original)
    preprocessed = work / 'base.dts'
    with preprocessed.open('wb') as out:
        subprocess.run(['cpp', '-nostdinc', '-undef', '-D__DTS__', '-x', 'assembler-with-cpp',
                        '-I' + str(work), '-I' + str(kernel / 'include'),
                        '-I' + str(kernel / 'scripts/dtc/include-prefixes'), str(source)],
                       stdout=out, check=True)
    dtb = work / 'base.dtb'
    subprocess.run([dtc, '-@', '-I', 'dts', '-O', 'dtb', '-o', str(dtb), str(preprocessed)], check=True)
    props = properties(dtb)
    assert not any(node.startswith('/h96-front-panel-i2c') for node, key in props)
    assert not any(key == 'mode-maskrom' for node, key in props)
    return dtb


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('kernel', type=Path)
    parser.add_argument('--dtc', default='dtc')
    parser.add_argument('--fdtoverlay', default='fdtoverlay')
    parser.add_argument('--base', action='append', type=Path, default=[])
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    work = ROOT / 'work' / ('dtbo-check-' + str(time.time_ns()))
    work.mkdir(parents=True)
    base = compile_base(args.kernel.resolve(), work, args.dtc)
    for source in sorted(OVERLAYS.glob('*.dts')):
        subprocess.run([args.dtc, '-@', '-I', 'dts', '-O', 'dtb', '-o',
                        str(work / (source.stem + '.dtbo')), str(source)], check=True)
    cases = [('defaults', ()), ('ir-off', ('ir',)), ('panel-off', ('panel',)),
             ('backlight-off', ('backlight',)), ('all-off', ('ir', 'panel', 'backlight'))]
    results = []
    for index, source in enumerate([base, *args.base]):
        before = hashlib.sha256(source.read_bytes()).hexdigest()
        voltage = properties(source)[('/opp-table-gpu/opp-1000000000', 'opp-microvolt')]
        for name, disabled in cases:
            output = work / f'applied-{index}-{name}.dtb'
            overlays = DEFAULTS + ['h96-disable-' + feature for feature in disabled]
            subprocess.run([args.fdtoverlay, '-i', str(source), '-o', str(output),
                            *[str(work / (overlay + '.dtbo')) for overlay in overlays]], check=True)
            check_features(output, disabled)
            assert properties(output)[('/opp-table-gpu/opp-1000000000', 'opp-microvolt')] == voltage
            results.append({'base': 'upstream-board' if index == 0 else source.name,
                            'case': name, 'result': 'PASS'})
        assert hashlib.sha256(source.read_bytes()).hexdigest() == before
    result = {'result': 'PASS', 'default_overlays': DEFAULTS, 'cases': results,
              'base_files_unchanged': True, 'kernel_dtb_patch': False, 'boot_tested': False}
    print(json.dumps(result, indent=2))
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
