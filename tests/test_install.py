# SPDX-License-Identifier: GPL-2.0-or-later
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import install


class InstallationChecks(unittest.TestCase):
    def setUp(self):
        self.work = ROOT / 'work' / ('install-test-' + str(time.time_ns()))
        self.source = self.work / 'support'
        self.builder = self.work / 'builder'
        (self.source / 'payload/userpatches').mkdir(parents=True)
        (self.source / 'payload/userpatches/current.conf').write_text('current support\n')
        self.builder.mkdir()
        (self.builder / 'base').write_text('builder fixture\n')
        subprocess.run(['git', 'init', '-q', str(self.builder)], check=True)
        subprocess.run(['git', '-C', str(self.builder), 'add', 'base'], check=True)
        subprocess.run(['git', '-C', str(self.builder), '-c', 'user.name=Test',
                        '-c', 'user.email=noreply@localhost', 'commit', '-qm', 'Add fixture'], check=True)
        revision = subprocess.check_output(['git', '-C', str(self.builder), 'rev-parse', 'HEAD'], text=True).strip()
        (self.source / 'sources.lock.json').write_text(json.dumps({'builder': {'commit': revision}}))
        (self.source / 'REPOSITORY').write_text('example/h96-test\n')
        self.retired = self.builder / 'userpatches/old-dtb.patch'
        self.retired.parent.mkdir()
        self.retired.write_text('previous DTB patch\n')
        self.marker = self.builder / 'userpatches/h96-installation.json'
        self.marker.write_text(json.dumps({'files': {'userpatches/old-dtb.patch': install.digest(self.retired)}}))
        self.original = self.marker.read_bytes()

    def run_install(self, *args):
        with mock.patch.object(install, 'ROOT', self.source), mock.patch.object(
                sys, 'argv', ['install.py', str(self.builder), *args]), contextlib.redirect_stdout(io.StringIO()):
            install.main()

    def test_retired_patch_moves_to_backup(self):
        self.run_install()
        self.assertFalse(self.retired.exists())
        backups = list(self.builder.glob('userpatches/.h96-backup/*/userpatches/old-dtb.patch'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), 'previous DTB patch\n')
        markers = list(self.builder.glob('userpatches/.h96-backup/*/userpatches/h96-installation.json'))
        self.assertEqual(markers[0].read_bytes(), self.original)
        self.assertEqual((self.builder / 'userpatches/current.conf').read_text(), 'current support\n')
        self.assertEqual(set(json.loads(self.marker.read_text())['files']), {'userpatches/current.conf'})

    def test_dry_run_preserves_old_patch(self):
        self.run_install('--dry-run')
        self.assertEqual(self.retired.read_text(), 'previous DTB patch\n')
        self.assertEqual(self.marker.read_bytes(), self.original)
        self.assertFalse((self.builder / 'userpatches/current.conf').exists())

    def test_modified_patch_stops_installation(self):
        self.retired.write_text('local changes\n')
        with self.assertRaises(RuntimeError):
            self.run_install()
        self.assertEqual(self.retired.read_text(), 'local changes\n')
        self.assertEqual(self.marker.read_bytes(), self.original)
        self.assertFalse((self.builder / 'userpatches/current.conf').exists())


if __name__ == '__main__':
    unittest.main()
