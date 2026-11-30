# SPDX-License-Identifier: GPL-2.0-or-later
import argparse
import importlib.util
import json
import pathlib
import subprocess
import sys
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('h96_release', ROOT / 'tools/release.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseChecks(unittest.TestCase):
    def test_stage_nested_batch_images(self):
        fixture = ROOT / 'work' / ('stage-test-' + str(time.time_ns()))
        builder = fixture / 'builder'
        images = builder / 'output/images/h96-max-v58/h96-test'
        images.mkdir(parents=True)
        (images / 'desktop.img.xz').write_bytes(b'desktop fixture')
        (images.parent.parent / 'server.img.xz').write_bytes(b'server fixture')
        output = fixture / 'staged'
        subprocess.run([sys.executable, str(ROOT / 'tools/stage-builder.py'), str(builder),
                        '--output', str(output), '--images'], check=True, capture_output=True)
        self.assertEqual((output / 'images/desktop.img.xz').read_bytes(), b'desktop fixture')
        self.assertEqual((output / 'images/server.img.xz').read_bytes(), b'server fixture')

    def test_split_roundtrip_and_corruption(self):
        fixture = ROOT / 'work' / ('release-test-' + str(time.time_ns()))
        fixture.mkdir(parents=True)
        (fixture / 'REPOSITORY').write_text('example/h96-test\n')
        (fixture / 'sources.lock.json').write_text('{}\n')
        (fixture / '.gitignore').write_text('/dist/\n')
        subprocess.run(['git', 'init', '-q', str(fixture)], check=True)
        subprocess.run(['git', '-C', str(fixture), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(fixture), '-c', 'user.name=Test', '-c', 'user.email=noreply@localhost',
                        'commit', '-qm', 'Add fixture'], check=True)
        source = fixture / 'dist/sources/payload~rc.bin'
        source.parent.mkdir(parents=True)
        original = bytes(range(256)) * 2
        source.write_bytes(original)
        previous_root, previous_limit = release.ROOT, release.LIMIT
        release.ROOT, release.LIMIT = fixture, 64
        try:
            release.prepare(argparse.Namespace(label='test', output=None, builder=None, historical=False, images=False, file=[]))
            bundle = fixture / 'dist/releases/test'
            manifest = release.verify(bundle)
            item = next(x for x in manifest['split_files'] if x['file'] == 'payload.rc.bin')
            self.assertEqual(item['original_file'], source.name)
            restored = b''.join((bundle / 'assets' / name).read_bytes() for name in item['parts'])
            self.assertEqual(original, restored)
            part = bundle / 'assets' / item['parts'][0]
            part.write_bytes(b'corrupted')
            with self.assertRaises(RuntimeError):
                release.verify(bundle)
        finally:
            release.ROOT, release.LIMIT = previous_root, previous_limit


if __name__ == '__main__':
    unittest.main()
