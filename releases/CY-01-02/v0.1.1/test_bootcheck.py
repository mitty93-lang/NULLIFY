# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC; NULLIFY creator Adam Joseph Rivers.
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from bootcheck import GUID, assess, read_flag

class BootTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def flag(self, name, value):
        (self.root / f'{name}-{GUID}').write_bytes(b'\x07\0\0\0' + bytes([value]))

    def pair(self, a, b):
        self.flag('SecureBoot', a)
        self.flag('SetupMode', b)
        return assess(self.root)

    def test_expected(self): self.assertEqual(self.pair(1, 0)[0], 0)
    def test_disabled(self): self.assertEqual(self.pair(0, 0)[0], 1)
    def test_setup(self): self.assertEqual(self.pair(0, 1)[0], 1)
    def test_inconsistent(self): self.assertEqual(self.pair(1, 1)[0], 1)
    def test_invalid_flag(self): self.assertEqual(self.pair(2, 0)[0], 2)
    def test_missing(self): self.assertEqual(assess(self.root)[1]['status'], 'UNKNOWN')
    def test_partial(self):
        self.flag('SecureBoot', 1)
        self.assertEqual(assess(self.root)[0], 2)
    def test_truncated(self):
        (self.root / f'SecureBoot-{GUID}').write_bytes(b'\0' * 4)
        with self.assertRaises(ValueError): read_flag(self.root, 'SecureBoot')
    def test_extra_bytes(self):
        (self.root / f'SecureBoot-{GUID}').write_bytes(b'\0' * 6)
        with self.assertRaises(ValueError): read_flag(self.root, 'SecureBoot')
    def test_attributes(self):
        self.flag('SecureBoot', 1)
        self.assertEqual(read_flag(self.root, 'SecureBoot')['attributes'], 7)
    def test_no_write(self):
        self.pair(1, 0)
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        assess(self.root)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})
    def test_cli(self):
        for a, b, expected in [(1, 0, 0), (0, 0, 1), (2, 0, 2)]:
            self.pair(a, b)
            p = subprocess.run([sys.executable, str(Path(__file__).with_name('bootcheck.py')), '--efivars', str(self.root)], capture_output=True, text=True)
            self.assertEqual(p.returncode, expected)
            self.assertEqual(json.loads(p.stdout)['source'], 'supplied_directory')

if __name__ == '__main__': unittest.main()
