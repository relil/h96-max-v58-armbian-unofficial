# SPDX-License-Identifier: GPL-2.0-or-later
import json
import os
import pathlib
import shutil
import subprocess
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class BatchChecks(unittest.TestCase):
    def setUp(self):
        self.fixture = ROOT / 'work' / ('batch-test-' + str(time.time_ns()))
        self.repo = self.fixture / 'support'
        self.builder = self.fixture / 'builder'
        self.repo.mkdir(parents=True)
        self.builder.mkdir()
        shutil.copy2(ROOT / 'build-desktops.sh', self.repo)
        shutil.copy2(ROOT / 'profiles.json', self.repo)
        self.profiles = [p for p in json.loads((ROOT / 'profiles.json').read_text())
                         if p['release'] in ['resolute', 'forky']]
        self.env = {k: v for k, v in os.environ.items()
                    if 'proxy' not in k.lower() and not k.startswith('H96_')}
        self.write('install.sh', '''#!/usr/bin/env python3
import json, pathlib, sys
builder = pathlib.Path(sys.argv[1])
if '--dry-run' not in sys.argv:
    directory = builder / 'userpatches'
    directory.mkdir(exist_ok=True)
    for profile in json.loads(pathlib.Path(__file__).with_name('profiles.json').read_text()):
        (directory / ('config-' + profile['id'] + '.conf')).write_text('current support')
''')
        self.write('build.sh', '''#!/usr/bin/env python3
import json, os, pathlib, sys
builder, profile = pathlib.Path(sys.argv[1]), sys.argv[2]
config = builder / 'userpatches' / ('config-' + profile + '.conf')
if not config.is_file():
    sys.exit('Missing configuration: ' + profile)
if '--dry-run' in sys.argv:
    sys.exit(0)
with (builder / 'calls.jsonl').open('a') as target:
    target.write(json.dumps({'profile': profile, 'args': sys.argv[3:],
                             'proxy': os.environ.get('http_proxy')}) + '\\n')
print('Build fixture: ' + profile)
sys.exit(23 if profile.endswith('-gnome') else 0)
''')

    def write(self, name, text):
        path = self.repo / name
        path.write_text(text)
        path.chmod(0o755)

    def run_batch(self, *args):
        return subprocess.run(['bash', str(self.repo / 'build-desktops.sh'), str(self.builder), *args],
                              env=self.env, text=True, capture_output=True)

    def install(self):
        subprocess.run([str(self.repo / 'install.sh'), str(self.builder)], check=True)

    def test_dry_run_covers_desktops_and_servers(self):
        self.install()
        result = self.run_batch('--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        listed = [line for line in result.stdout.splitlines() if line.startswith('h96-v58-')]
        self.assertEqual(listed, [p['id'] for p in self.profiles])
        self.assertEqual(len(listed), 22)
        self.assertEqual(sum(not p['desktop'] for p in self.profiles), 4)
        self.assertFalse((self.builder / 'output').exists())
        self.assertFalse((self.builder / 'calls.jsonl').exists())

    def test_missing_config_stops_preflight(self):
        self.install()
        self.write('install.sh', '#!/usr/bin/env bash\nexit 0\n')
        missing = self.builder / 'userpatches/config-h96-v58-ubuntu-resolute-gnome.conf'
        missing.rename(missing.with_suffix('.saved'))
        result = self.run_batch()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Missing configuration', result.stderr)
        self.assertFalse((self.builder / 'calls.jsonl').exists())

    def test_install_restore_and_failure_continuation(self):
        (self.repo / '.env.proxy').write_text(
            'export http_proxy=http://proxy.example.invalid:3128\n')
        result = self.run_batch()
        self.assertEqual(result.returncode, 1, result.stderr)
        calls = [json.loads(line) for line in (self.builder / 'calls.jsonl').read_text().splitlines()]
        self.assertEqual([c['profile'] for c in calls], [p['id'] for p in self.profiles])
        for call in calls:
            self.assertEqual(call['proxy'], 'http://proxy.example.invalid:3128')
            for flag in ['H96_IR=yes', 'H96_FRONT_PANEL=yes', 'H96_BOOT_LIGHT=yes',
                         'H96_GPU_OVERCLOCK=no', 'H96_LIBMALI_KERNEL=no']:
                self.assertIn(flag, call['args'])
            self.assertTrue(any(v.startswith('EXTRA_ROOTFS_NAME=-h96-') for v in call['args']))
            self.assertTrue(any(v.startswith('MAKE_FOLDERS=h96-') for v in call['args']))
        results, = self.builder.glob('output/h96-batch/*/results.tsv')
        rows = [line.split('\t') for line in results.read_text().splitlines()[1:]]
        self.assertEqual(len(rows), 22)
        self.assertEqual(sum(row[1] == '23' for row in rows), 2)
        self.assertTrue(all(pathlib.Path(row[2]).is_file() for row in rows))
        self.assertIn('Completed 22 profiles. Failed: 2.', result.stdout)


if __name__ == '__main__':
    unittest.main()
