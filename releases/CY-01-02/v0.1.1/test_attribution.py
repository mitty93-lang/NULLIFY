# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# NULLIFY project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import subprocess,sys,unittest
from pathlib import Path
class AttributionTests(unittest.TestCase):
    def test_help(self):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name('bootcheck.py')),'--help'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0)
        self.assertIn('Adam Joseph Rivers',p.stderr)
        self.assertIn('Synthicsoft Labs LLC',p.stderr)
        self.assertIn('https://github.com/mitty93-lang/NULLIFY',p.stderr)
    def test_missing_evidence_or_arguments(self):
        p=subprocess.run([sys.executable,str(Path(__file__).with_name('bootcheck.py'))]+(['--efivars', '/nullify-nonexistent-evidence']),capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertIn('Adam Joseph Rivers',p.stderr)
if __name__=='__main__': unittest.main()
