# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import json,pathlib,stat,subprocess,sys,tempfile,unittest,zipfile
import restorecheck as m
class T(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.d=pathlib.Path(self.tmp.name);self.z=self.d/'backup.zip';self.root=self.d/'restored';self.root.mkdir();self.file=self.root/'a.txt';self.file.write_bytes(b'abc');self.make([('a.txt',b'abc')])
 def tearDown(self):self.tmp.cleanup()
 def make(self,entries):
  with zipfile.ZipFile(self.z,'w',compression=zipfile.ZIP_DEFLATED) as z:
   for k,v in entries:z.writestr(k,v)
 def result(self):return m.review(self.z,self.root)['results'][0]['status']
 def test_match(self):self.assertEqual(self.result(),'MATCH')
 def test_mismatch(self):self.file.write_bytes(b'xyz');self.assertEqual(self.result(),'CONTENT_MISMATCH')
 def test_size(self):self.file.write_bytes(b'long');self.assertEqual(self.result(),'SIZE_MISMATCH')
 def test_missing(self):self.file.unlink();self.assertEqual(self.result(),'MISSING')
 def test_directory(self):self.file.unlink();self.file.mkdir();self.assertEqual(self.result(),'NOT_REGULAR')
 def test_nested(self):self.make([('nested/x',b'hello')]);(self.root/'nested').mkdir();(self.root/'nested/x').write_bytes(b'hello');self.assertEqual(self.result(),'MATCH')
 def test_unsafe(self):
  for k in ('../a','/a','C:/a','a\\b','a/../b','CON'):
   self.make([(k,b'x')]);self.assertRaises(ValueError,m.review,self.z,self.root)
 def test_collision(self):self.make([('A.txt',b'x'),('a.txt',b'x')]);self.assertRaises(ValueError,m.review,self.z,self.root)
 def test_symlink(self):
  self.file.unlink();self.file.symlink_to(self.z);self.assertEqual(self.result(),'UNSAFE_RESTORE_PATH')
 def test_archive_symlink(self):
  i=zipfile.ZipInfo('a.txt');i.create_system=3;i.external_attr=(stat.S_IFLNK|0o777)<<16;self.make([(i,b'elsewhere')]);self.assertRaises(ValueError,m.review,self.z,self.root)
 def test_empty(self):self.make([]);self.assertRaises(ValueError,m.review,self.z,self.root)
 def test_cli(self):
  r=subprocess.run([sys.executable,m.__file__,str(self.z),str(self.root)],capture_output=True,text=True);self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['matched'],1)
 def test_cli_missing(self):self.file.unlink();self.assertEqual(subprocess.run([sys.executable,m.__file__,str(self.z),str(self.root)],capture_output=True).returncode,1)
 def test_cli_bad(self):self.z.write_bytes(b'bad');self.assertEqual(subprocess.run([sys.executable,m.__file__,str(self.z),str(self.root)],capture_output=True).returncode,2)
