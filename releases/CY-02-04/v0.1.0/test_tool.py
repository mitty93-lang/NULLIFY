# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import unittest,tempfile,pathlib,subprocess,sys,json
import integrity as m
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.p=pathlib.Path(self.tmp.name);self.r=self.p/'root';self.r.mkdir();(self.r/'a').write_text('original');self.b=self.p/'baseline.json'
 def tearDown(self):self.tmp.cleanup()
 def cli(self,mode,baseline=None):return subprocess.run([sys.executable,m.__file__,mode,str(self.r),str(baseline or self.b)],capture_output=True,text=True)
 def test_match(self):self.assertEqual(m.compare(m.snapshot(self.r),m.snapshot(self.r))['status'],'MATCH')
 def test_changed(self):a=m.snapshot(self.r);(self.r/'a').write_text('changed');self.assertEqual(m.compare(a,m.snapshot(self.r))['changed'],['a'])
 def test_added(self):a=m.snapshot(self.r);(self.r/'b').touch();self.assertEqual(m.compare(a,m.snapshot(self.r))['added'],['b'])
 def test_missing(self):a=m.snapshot(self.r);(self.r/'a').unlink();self.assertEqual(m.compare(a,m.snapshot(self.r))['missing'],['a'])
 def test_bad_baseline(self):
  with self.assertRaises(ValueError):m.validate({})
 def test_cli_success(self):self.assertEqual(self.cli('snapshot').returncode,0);r=self.cli('check');self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'MATCH')
 def test_cli_drift(self):self.cli('snapshot');(self.r/'a').write_text('other');self.assertEqual(self.cli('check').returncode,1)
 def test_cli_error(self):self.assertEqual(self.cli('check').returncode,2)
 def test_no_overwrite(self):self.cli('snapshot');self.assertEqual(self.cli('snapshot').returncode,2)
 def test_inside_root(self):self.assertEqual(self.cli('snapshot',self.r/'base').returncode,2)
 def test_symlink(self):
  try:(self.r/'link').symlink_to(self.r/'a')
  except OSError:self.skipTest('symlinks unsupported')
  self.assertIn('link',m.snapshot(self.r)['skipped'])
