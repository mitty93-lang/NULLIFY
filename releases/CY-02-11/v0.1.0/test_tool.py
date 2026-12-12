# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import unittest,tempfile,pathlib,subprocess,sys,json
import pkgreview as m
class T(unittest.TestCase):
 def p(self,s):return m.parse(s.encode())
 def test_match(self):a=self.p('bash\t5.2.1-2\tinstalled');self.assertEqual(m.compare(a,a)['status'],'MATCH')
 def test_change(self):a=self.p('bash\t1.0\tinstalled');b=self.p('bash\t2.0\tinstalled');self.assertEqual(m.compare(a,b)['changed'][0]['package'],'bash')
 def test_arch(self):self.assertIn('libc6:amd64',self.p('libc6:amd64\t2:1.0~rc1-2\tinstalled'))
 def test_added(self):a=self.p('bash\t1\tinstalled');b=self.p('bash\t1\tinstalled\nvim\t2\tinstalled');self.assertEqual(m.compare(a,b)['added'],['vim'])
 def test_removed(self):a=self.p('bash\t1\tinstalled');b=self.p('bash\t1\tconfig-files');self.assertEqual(m.compare(a,b)['missing'],['bash'])
 def test_incomplete(self):a=self.p('bash\t1\tinstalled');b=self.p('bash\t1\tinstalled\nvim\t2\tunpacked');self.assertEqual(m.compare(a,b)['status'],'REVIEW')
 def test_bad(self):
  for s in ('','x','bash\tbad\tinstalled','bash\t1\tbad','bash\t1\tinstalled\nbash\t1\tinstalled'):
   with self.assertRaises(ValueError):self.p(s)
 def test_cli(self):
  with tempfile.TemporaryDirectory() as d:
   a=pathlib.Path(d)/'a.tsv';b=pathlib.Path(d)/'b.tsv';a.write_text('bash\t1\tinstalled\n');b.write_text('bash\t2\tinstalled\n');r=subprocess.run([sys.executable,m.__file__,str(a),str(b)],capture_output=True,text=True);self.assertEqual(r.returncode,1);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'DRIFT')
 def test_real_inventory(self):
  import shutil
  if not shutil.which('dpkg-query'):self.skipTest('dpkg-query unavailable')
  r=subprocess.run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Status}\n'],capture_output=True,check=True);a=m.parse(r.stdout);self.assertGreater(len(a),0);self.assertEqual(m.compare(a,a)['changed'],[])
