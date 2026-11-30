#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import json
import pathlib
import shutil
import struct
import subprocess
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]


from fdt import properties


parser = argparse.ArgumentParser()
parser.add_argument('kernel', type=pathlib.Path)
parser.add_argument('--dtc', default='dtc')
parser.add_argument('--report', type=pathlib.Path)
a = parser.parse_args()
kernel = a.kernel.resolve()
work = ROOT / 'work' / f'dtb-check-{time.time_ns()}'
work.mkdir(parents=True)
for source in (kernel / 'arch/arm64/boot/dts/rockchip').glob('*.dtsi'):
    shutil.copy2(source, work / source.name)
name = 'arch/arm64/boot/dts/rockchip/rk3588-h96-max-v58.dts'
original = subprocess.check_output(['git', '-c', 'safe.directory=' + str(kernel), '-C', str(kernel), 'show', 'HEAD:' + name])
(work / 'rk3588-h96-max-v58.dts').write_bytes(original)
patch = ROOT / 'payload/userpatches/kernel/archive/rockchip64-7.3/zzz-h96-v58-board-support.patch'
stage = work / 'arch/arm64/boot/dts/rockchip'
stage.mkdir(parents=True)
shutil.copy2(work / 'rk3588-h96-max-v58.dts', stage)
subprocess.run(['patch', '-p1', '-i', str(patch)], cwd=work, check=True, stdout=subprocess.DEVNULL)
for file in stage.iterdir():
    shutil.copy2(file, work / file.name)
preprocessed = work / 'board.dts'
with preprocessed.open('wb') as out:
    subprocess.run(['cpp', '-nostdinc', '-undef', '-D__DTS__', '-x', 'assembler-with-cpp',
                    '-I' + str(work), '-I' + str(kernel / 'include'),
                    '-I' + str(kernel / 'scripts/dtc/include-prefixes'),
                    str(work / 'rk3588-h96-max-v58.dts')], stdout=out, check=True)
dtb = work / 'board.dtb'
with (work / 'dtc.log').open('w') as err:
    subprocess.run([a.dtc, '-@', '-I', 'dts', '-O', 'dtb', '-o', str(dtb), str(preprocessed)], stderr=err, check=True)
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
assert props.get((ir, 'status'), b'okay\0') == b'okay\0'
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
assert struct.unpack('>3I', props[('/opp-table-gpu/opp-1000000000', 'opp-microvolt')]) == (850000, 850000, 850000)
result = {'result': 'PASS', 'npu_cores': len(cores), 'npu_iommus': len(iommus), 'hdmi_audio': True, 'front_panel': True,
          'digit_grids': [1, 2, 3, 4], 'icons': 5, 'overclock_default': False, 'maskrom_dt': True, 'ir_gpio': 28, 'ir_receivers': 1, 'boot_tested': False}
print(json.dumps(result, indent=2))
if a.report:
    a.report.write_text(json.dumps(result, indent=2) + '\n')
