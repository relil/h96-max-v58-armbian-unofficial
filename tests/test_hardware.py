#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import importlib.machinery
import importlib.util
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest
from test_overlays import BASE

ROOT = Path(__file__).resolve().parents[1]
ROOTFS = ROOT / 'payload/userpatches/overlay/h96/rootfs'
loader = importlib.machinery.SourceFileLoader('h96_hardware', str(ROOTFS / 'usr/sbin/h96-hardware'))
spec = importlib.util.spec_from_loader(loader.name, loader)
hardware = importlib.util.module_from_spec(spec)
loader.exec_module(hardware)


class HardwareControls(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.boot = self.root / 'boot'
        (self.boot / 'overlay-user').mkdir(parents=True)
        self.original = 'rootdev=UUID=test-root\nuser_overlays=h96-gpu-1200 h96-maskrom\nconsole=both\n'
        (self.boot / 'armbianEnv.txt').write_text(self.original)
        for name in hardware.OVERLAYS.values():
            (self.boot / 'overlay-user' / (name + '.dtbo')).touch()
        for name in hardware.BASE_OVERLAYS:
            (self.boot / 'overlay-user' / (name + '.dtbo')).touch()

    def test_initialize_preserves_disabling_overlays(self):
        (self.boot / 'armbianEnv.txt').write_text(
            'rootdev=UUID=test-root\nuser_overlays=h96-disable-panel h96-maskrom h96-gpu-1200\n')
        hardware.initialize(self.root)
        self.assertEqual(hardware.environment(self.root)[3],
                         list(hardware.BASE_OVERLAYS) + ['h96-disable-panel', 'h96-gpu-1200'])
        self.assertFalse(hardware.enabled(self.root, 'panel'))
        self.assertIn('rootdev=UUID=test-root\n', (self.boot / 'armbianEnv.txt').read_text())
        count = len(list(self.boot.glob('armbianEnv.txt.h96-backup-*')))
        hardware.initialize(self.root)
        self.assertEqual(len(list(self.boot.glob('armbianEnv.txt.h96-backup-*'))), count)

    def test_initialize_missing_overlay_keeps_environment(self):
        path = self.boot / 'overlay-user/h96-npu.dtbo'
        path.rename(path.with_suffix('.saved'))
        with self.assertRaises(ValueError):
            hardware.initialize(self.root)
        self.assertEqual((self.boot / 'armbianEnv.txt').read_text(), self.original)

    def test_toggle_retains_boot_parameters_and_backup(self):
        hardware.configure(self.root, 'ir', False)
        hardware.configure(self.root, 'panel', False)
        self.assertFalse(hardware.enabled(self.root, 'ir'))
        self.assertTrue(hardware.enabled(self.root, 'backlight'))
        hardware.configure(self.root, 'ir', True)
        self.assertEqual(hardware.environment(self.root)[3],
                         ['h96-gpu-1200', 'h96-maskrom', 'h96-disable-panel'])
        self.assertIn('rootdev=UUID=test-root\n', (self.boot / 'armbianEnv.txt').read_text())
        backups = list(self.boot.glob('armbianEnv.txt.h96-backup-*'))
        self.assertEqual(len(backups), 3)
        self.assertIn(self.original, [p.read_text() for p in backups])

    def test_idempotent_toggle(self):
        hardware.configure(self.root, 'backlight', False)
        hardware.configure(self.root, 'backlight', False)
        self.assertEqual(len(list(self.boot.glob('armbianEnv.txt.h96-backup-*'))), 1)

    def test_missing_overlay_does_not_change_boot(self):
        path = self.boot / 'overlay-user/h96-disable-ir.dtbo'
        path.rename(path.with_suffix('.saved'))
        with self.assertRaises(ValueError):
            hardware.configure(self.root, 'ir', False)
        self.assertEqual((self.boot / 'armbianEnv.txt').read_text(), self.original)

    def test_duplicate_setting_is_rejected(self):
        (self.boot / 'armbianEnv.txt').write_text(self.original + 'user_overlays=other\n')
        with self.assertRaises(ValueError):
            hardware.configure(self.root, 'ir', False)

    def test_quoted_overlay_list(self):
        (self.boot / 'armbianEnv.txt').write_text('user_overlays="h96-gpu-1200 h96-maskrom"\n')
        hardware.configure(self.root, 'backlight', False)
        self.assertEqual(hardware.environment(self.root)[3],
                         ['h96-gpu-1200', 'h96-maskrom', 'h96-disable-backlight'])


@unittest.skipUnless(all(shutil.which(n) for n in ['dtc', 'fdtoverlay', 'systemctl']), 'Device Tree tools and systemctl are required')
class ImageIntegration(unittest.TestCase):
    def image(self, disable):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / 'boot').mkdir()
        original = 'rootdev=UUID=test-root\nuser_overlays=h96-gpu-1200 h96-maskrom\n'
        (root / 'boot/armbianEnv.txt').write_text(original)
        (root / 'boot/dtb/rockchip').mkdir(parents=True)
        source = root / 'base.dts'
        source.write_text(BASE)
        subprocess.run(['dtc', '-@', '-I', 'dts', '-O', 'dtb', '-o',
                        str(root / 'boot/dtb/rockchip/rk3588-h96-max-v58.dtb'), str(source)],
                       check=True, capture_output=True)
        script = '''
set -euo pipefail
source "$BOARD_SOURCE"
run_host_command_logged() { "$@"; }
chroot_sdcard() { shift; systemctl --root "$SDCARD" "$@"; }
exit_with_error() { echo "$*" >&2; exit 1; }
post_family_tweaks__h96_v58_runtime
image_specific_armbian_env_ready__h96_v58_hardware
'''
        env = dict(os.environ, BOARD_SOURCE=str(ROOT / 'payload/config/boards/h96-max-v58.conf'),
                   USERPATCHES_PATH=str(ROOT / 'payload/userpatches'), SDCARD=str(root),
                   H96_IR='no' if disable else 'yes', H96_FRONT_PANEL='no' if disable else 'yes',
                   H96_BOOT_LIGHT='no' if disable else 'yes', H96_GPU_OVERCLOCK='no')
        subprocess.run(['bash', '-c', script], env=env, check=True, capture_output=True, text=True)
        for service in ['h96-front-panel.service', 'h96-boot-led.service']:
            self.assertTrue((root / 'etc/systemd/system/multi-user.target.wants' / service).is_symlink())
        for feature, overlay in hardware.OVERLAYS.items():
            self.assertTrue((root / 'boot/overlay-user' / (overlay + '.dtbo')).is_file())
            self.assertEqual(hardware.enabled(root, feature), not disable)
        self.assertTrue(os.access(root / 'usr/sbin/h96-hardware', os.X_OK))
        self.assertTrue((root / 'etc/udev/rules.d/90-h96-ir.rules').exists())
        return root, original

    def test_first_boot_defaults(self):
        root, _ = self.image(False)
        self.assertEqual(hardware.environment(root)[3],
                         list(hardware.BASE_OVERLAYS) + ['h96-gpu-1200'])
        self.assertIn('rootdev=UUID=test-root\n', (root / 'boot/armbianEnv.txt').read_text())

    def test_build_flags_disable_all_features(self):
        root, _ = self.image(True)
        self.assertEqual(hardware.environment(root)[3],
                         list(hardware.BASE_OVERLAYS) +
                         ['h96-gpu-1200', 'h96-disable-ir', 'h96-disable-panel', 'h96-disable-backlight'])

    def test_package_overlay_install_preserves_backups(self):
        root, _ = self.image(True)
        dest = root / 'boot/overlay-user/h96-front-panel.dtbo'
        dest.write_bytes(b'previous overlay fixture')
        hardware.install_overlays(root)
        backups = list(dest.parent.glob(dest.name + '.h96-backup-*'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b'previous overlay fixture')
        self.assertFalse(hardware.enabled(root, 'panel'))
        hardware.install_overlays(root)
        self.assertEqual(len(list(dest.parent.glob(dest.name + '.h96-backup-*'))), 1)

    def test_package_compile_failure_preserves_installation(self):
        root, _ = self.image(False)
        before = (root / 'boot/armbianEnv.txt').read_bytes()
        overlays = {p.name: p.read_bytes() for p in (root / 'boot/overlay-user').glob('*.dtbo')}
        (root / 'usr/share/h96/overlays/broken.dts').write_text('invalid fixture')
        with self.assertRaises(subprocess.CalledProcessError):
            hardware.install_overlays(root)
        self.assertEqual((root / 'boot/armbianEnv.txt').read_bytes(), before)
        self.assertEqual({p.name: p.read_bytes() for p in (root / 'boot/overlay-user').glob('*.dtbo')}, overlays)

    def test_incompatible_package_keeps_existing_configuration(self):
        root, _ = self.image(False)
        before = (root / 'boot/armbianEnv.txt').read_bytes()
        dest = root / 'boot/overlay-user/h96-npu.dtbo'
        overlay = dest.read_bytes()
        source = root / 'base.dts'
        source.write_text(BASE.replace('rknn_core_2:', 'unsupported_core:'))
        subprocess.run(['dtc', '-@', '-I', 'dts', '-O', 'dtb', '-o',
                        str(root / 'boot/dtb/rockchip/rk3588-h96-max-v58.dtb'), str(source)],
                       check=True, capture_output=True)
        with self.assertRaises(subprocess.CalledProcessError):
            hardware.install_overlays(root)
        self.assertEqual((root / 'boot/armbianEnv.txt').read_bytes(), before)
        self.assertEqual(dest.read_bytes(), overlay)


if __name__ == '__main__':
    unittest.main()
