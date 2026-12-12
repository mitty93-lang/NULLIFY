# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import unittest,tempfile,pathlib,subprocess,sys,json
import servicecheck as m
class T(unittest.TestCase):
 def good(self):return {k:sorted(v)[0] for k,v in m.POLICY.items()}
 def test_match(self):self.assertEqual(m.assess(self.good())['status'],'BASELINE_MATCH')
 def test_no_privileges(self):a=self.good();a['NoNewPrivileges']='no';self.assertEqual(m.assess(a)['findings'][0]['property'],'NoNewPrivileges')
 def test_system(self):a=self.good();a['ProtectSystem']='full';self.assertEqual(m.assess(a)['status'],'REVIEW')
 def test_unknown(self):a=self.good();del a['ProtectHome'];self.assertEqual(m.assess(a)['unknown'],['ProtectHome']);self.assertEqual(m.assess(a)['status'],'INCOMPLETE')
 def test_home_modes(self):
  for v in ('yes','read-only','tmpfs'):
   a=self.good();a['ProtectHome']=v;self.assertEqual(m.assess(a)['status'],'BASELINE_MATCH')
 def test_tmp_modes(self):a=self.good();a['PrivateTmp']='disconnected';self.assertEqual(m.assess(a)['status'],'BASELINE_MATCH')
 def test_parse(self):self.assertEqual(m.parse(b'NoNewPrivileges=yes\nPrivateTmp=no\n')['PrivateTmp'],'no')
 def test_bad(self):
  for v in (b'',b'bad',b'NoNewPrivileges=yes\nNoNewPrivileges=no',b'bad key=yes'):
   with self.assertRaises(ValueError):m.parse(v)
 def cli(self,data):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'unit.txt';p.write_text(data);return subprocess.run([sys.executable,m.__file__,str(p)],capture_output=True,text=True)
 def test_cli(self):r=self.cli('\n'.join(k+'='+v for k,v in self.good().items()));self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'BASELINE_MATCH')
 def test_cli_review(self):self.assertEqual(self.cli('NoNewPrivileges=no').returncode,1)
 def test_cli_incomplete(self):self.assertEqual(self.cli('NoNewPrivileges=yes').returncode,2)
 def test_cli_malformed(self):self.assertEqual(self.cli('invalid').returncode,2)
