# SPDX-License-Identifier: GPL-2.0-or-later
import importlib.machinery
import importlib.util
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from fdt import properties

loader = importlib.machinery.SourceFileLoader('check_dtb', str(ROOT / 'tools/check-dtb.py'))
spec = importlib.util.spec_from_loader(loader.name, loader)
checker = importlib.util.module_from_spec(spec)
loader.exec_module(checker)

BASE = '''/dts-v1/;
/ {
    #address-cells = <2>;
    #size-cells = <2>;
    model = "original fixture";
    compatible = "haochuangyi,h96-max-v58";
    hdmi0_sound: hdmi0-sound { status = "disabled"; };
    i2s5_8ch: i2s@fddf0000 { status = "disabled"; };
    vcc5v0_sys: regulator-5v0-sys { regulator-name = "fixture-5v"; };
    pinctrl: pinctrl {
        pcfg_pull_up: pcfg-pull-up {};
        gpio0: gpio@fd8a0000 { gpio-controller; #gpio-cells = <2>; };
        gpio3: gpio@fec40000 { gpio-controller; #gpio-cells = <2>; };
        i2c2m0_xfer: i2c2m0-xfer {};
        ir_pin: ir-pin { rockchip,pins = <0 28 0 0>; };
    };
    i2c2: i2c@feaa0000 {
        #address-cells = <1>; #size-cells = <0>;
        status = "disabled";
    };
    power-management@fd8d8000 {
        power-controller {
            pd_npu: power-domain@8 {};
        };
    };
    rknn_core_0: npu@fdab0000 {
        compatible = "rockchip,rk3588-rknn-core";
        iommus = <&rknn_mmu_0>; status = "disabled";
    };
    rknn_core_1: npu@fdac0000 {
        compatible = "rockchip,rk3588-rknn-core";
        iommus = <&rknn_mmu_1>; status = "disabled";
    };
    rknn_core_2: npu@fdad0000 {
        compatible = "rockchip,rk3588-rknn-core";
        iommus = <&rknn_mmu_2>; status = "disabled";
    };
    rknn_mmu_0: iommu@fdab9000 { status = "disabled"; };
    rknn_mmu_1: iommu@fdaca000 { status = "disabled"; };
    rknn_mmu_2: iommu@fdada000 { status = "disabled"; };
    ir-receiver {
        compatible = "gpio-ir-receiver";
        gpios = <&gpio0 28 1>; pinctrl-0 = <&ir_pin>;
    };
    pwm@fd8b0030 { status = "disabled"; };
    leds { led { linux,default-trigger = "heartbeat"; default-state = "on"; }; };
    opp-table-gpu { opp-1000000000 { opp-microvolt = <850000 850000 850000>; }; };
};
'''


@unittest.skipUnless(shutil.which('dtc') and shutil.which('fdtoverlay'), 'Device Tree tools are required')
class OverlayChecks(unittest.TestCase):
    def setUp(self):
        self.work = ROOT / 'work' / ('overlay-test-' + str(time.time_ns()))
        self.work.mkdir(parents=True)
        self.base = self.compile('base', BASE)
        for source in checker.OVERLAYS.glob('*.dts'):
            self.compile(source.stem, source.read_text(), '.dtbo')

    def compile(self, name, text, suffix='.dtb'):
        source = self.work / (name + '.dts')
        source.write_text(text)
        output = self.work / (name + suffix)
        subprocess.run(['dtc', '-@', '-I', 'dts', '-O', 'dtb', '-o', str(output), str(source)],
                       check=True, capture_output=True)
        return output

    def apply(self, base, extra=(), name='applied'):
        output = self.work / (name + '.dtb')
        subprocess.run(['fdtoverlay', '-i', str(base), '-o', str(output),
                        *[str(self.work / (n + '.dtbo')) for n in checker.DEFAULTS + list(extra)]],
                       check=True, capture_output=True)
        return output

    def test_features_survive_base_dtb_replacement(self):
        before = self.base.read_bytes()
        output = self.apply(self.base)
        checker.check_features(output)
        self.assertEqual(self.base.read_bytes(), before)
        updated = self.compile('updated', BASE.replace('original fixture', 'updated fixture'))
        output = self.apply(updated, name='updated-applied')
        checker.check_features(output)
        self.assertEqual(properties(output)[('/', 'model')], b'updated fixture\0')
        self.assertEqual(properties(self.base)[('/hdmi0-sound', 'status')], b'disabled\0')
        props = properties(output)
        regulator = struct.unpack('>I', props[('/i2c@feaa0000/regulator@42', 'phandle')])[0]
        self.assertEqual(props[('/power-management@fd8d8000/power-controller/power-domain@8',
                                'domain-supply')], struct.pack('>I', regulator))
        for address in ['fdab0000', 'fdac0000', 'fdad0000']:
            self.assertEqual(props[('/npu@' + address, 'npu-supply')], struct.pack('>I', regulator))
            self.assertEqual(props[('/npu@' + address, 'sram-supply')], struct.pack('>I', regulator))

    def test_disabling_overlays_override_defaults(self):
        disabled = ['ir', 'panel', 'backlight']
        output = self.apply(self.base, ['h96-disable-' + n for n in disabled])
        checker.check_features(output, disabled)

    def test_existing_board_additions_remain_compatible(self):
        first = self.apply(self.base, name='first')
        second = self.apply(first, name='second')
        checker.check_features(second)

    def test_missing_base_symbol_fails(self):
        base = self.compile('incompatible', BASE.replace('rknn_core_2:', 'unsupported_core:'))
        before = base.read_bytes()
        with self.assertRaises(subprocess.CalledProcessError):
            self.apply(base)
        self.assertEqual(base.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
