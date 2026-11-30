#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import ir_keymaps as ir


class InfraredTests(unittest.TestCase):
    def test_rockchip_command_is_inverted(self):
        self.assertEqual(ir.scancode(0xfe01, 0xbf), ('nec', 0x0140))
        self.assertEqual(ir.scancode(0xfe01, 0xe9), ('nec', 0x0116))
        self.assertEqual(ir.scancode(0x7f80, 0x7e), ('nec', 0x8081))

    def test_necx_address_byte_order(self):
        self.assertEqual(ir.scancode(0x1dcc, 0xee), ('necx', 0xcc1d11))
        self.assertEqual(ir.scancode(0xfd01, 0x23), ('necx', 0x01fddc))
        self.assertEqual(ir.scancode(0x4040, 0xb2), ('necx', 0x40404d))

    def test_reject_out_of_range(self):
        for usercode, command in [(0x10000, 0), (0, 0x100), (-1, 0), (0, -1)]:
            with self.subTest(usercode=usercode, command=command), self.assertRaises(ValueError):
                ir.scancode(usercode, command)

    def test_duplicate_uses_first_vendor_entry(self):
        profile = {'usercode': '0x1dcc', 'keys': [
            ['0xf9', 401, 'KEY_VIDEO_NEXT'], ['0xf9', 6, 'KEY_5']]}
        entries, conflicts = ir.convert(profile, desktop=False)
        self.assertEqual(entries, {('necx', 0xcc1d06): 'KEY_VIDEO_NEXT'})
        self.assertEqual(conflicts[0]['ignored_key'], 'KEY_5')

    def test_desktop_ok_and_mouse(self):
        profile = {'usercode': '0xfe01', 'keys': [
            ['0xec', 232, 'KEY_REPLY'], ['0xff', 388, 'KEY_TEXT']]}
        self.assertEqual(ir.convert(profile)[0], {('nec', 0x0113): 'KEY_ENTER'})
        self.assertEqual(len(ir.convert(profile, desktop=False)[0]), 2)

    def test_reject_incompatible_remote_merge(self):
        with self.assertRaises(ValueError):
            ir.merge([{('nec', 0x0141): 'KEY_MUTE'}, {('nec', 0x0141): 'KEY_POWER'}])
        with self.assertRaises(ValueError):
            ir.merge([{('nec', 0x0014): 'KEY_POWER'}, {('necx', 0x0014): 'KEY_POWER'}])

    @unittest.skipUnless(shutil.which('dtc'), 'dtc is required')
    def test_import_binary_cells(self):
        with tempfile.TemporaryDirectory() as directory:
            base = pathlib.Path(directory)
            dts, dtb, header = base / 'ir.dts', base / 'ir.dtb', base / 'codes.h'
            header.write_text('#define KEY_POWER 116\n#define KEY_UP 103\n')
            dts.write_text('/dts-v1/; / { pwm { ir_key1 { rockchip,usercode = <0xfe01>; '
                           'rockchip,key_table = <0xbf 116 0xe9 103>; }; }; };\n')
            subprocess.run(['dtc', '-I', 'dts', '-O', 'dtb', '-o', str(dtb), str(dts)], check=True)
            data = ir.extract(dtb, header, 'test fixture')
            entries, _ = ir.convert(data['profiles'][0])
            self.assertEqual(entries, {('nec', 0x0140): 'KEY_POWER', ('nec', 0x0116): 'KEY_UP'})
            header.write_text('#define KEY_POWER 116\n')
            with self.assertRaises(ValueError):
                ir.extract(dtb, header, 'test fixture')

    def test_generated_tables_are_current(self):
        report = ir.generate(check=True)
        self.assertGreater(report['default_scancodes'], 100)
        self.assertEqual(len(report['duplicates']), 5)


if __name__ == '__main__':
    unittest.main()
