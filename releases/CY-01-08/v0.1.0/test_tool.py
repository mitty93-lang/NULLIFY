# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import copy,hashlib,json,pathlib,subprocess,sys,tempfile,unittest
import suppliercheck as m
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.data={'components':[{'id':'c1','supplier':'Example Supplier','serial':'s1','part':'p1','evidence':[]}]};self.c=self.data['components'][0]
  for k in ('origin','receipt'):
   b=(k+' sample document').encode();(self.root/(k+'.txt')).write_bytes(b);self.c['evidence'].append({'kind':k,'path':k+'.txt','sha256':hashlib.sha256(b).hexdigest()})
 def tearDown(self):self.tmp.cleanup()
 def review(self):return m.review(self.data['components'],self.root)
 def test_match(self):self.assertEqual(self.review()['review_count'],0)
 def test_changed(self):(self.root/'origin.txt').write_text('changed');self.assertIn('origin: HASH_MISMATCH',self.review()['components'][0]['issues'])
 def test_missing(self):(self.root/'receipt.txt').unlink();self.assertIn('receipt: MISSING',self.review()['components'][0]['issues'])
 def test_empty_evidence(self):self.c['evidence']=[];self.assertEqual(len(self.review()['components'][0]['issues']),2)
 def test_duplicate_id(self):self.data['components'].append(copy.deepcopy(self.c));self.assertRaises(ValueError,self.review)
 def test_duplicate_serial(self):x=copy.deepcopy(self.c);x['id']='c2';self.data['components'].append(x);self.assertEqual(self.review()['review_count'],1)
 def test_missing_field(self):del self.c['supplier'];self.assertRaises(ValueError,self.review)
 def test_bad_digest(self):self.c['evidence'][0]['sha256']='x';self.assertRaises(ValueError,self.review)
 def test_path_escape(self):self.c['evidence'][0]['path']='../origin.txt';self.assertRaises(ValueError,self.review)
 def test_symlink(self):(self.root/'link').symlink_to(self.root/'origin.txt');self.c['evidence'][0]['path']='link';self.assertRaises(ValueError,self.review)
 def test_duplicate_json(self):p=self.root/'bad.json';p.write_text('{"components":[],"components":[]}');self.assertRaises(ValueError,m.parse,p)
 def cli(self):p=self.root/'manifest.json';p.write_text(json.dumps(self.data));return subprocess.run([sys.executable,m.__file__,str(p),str(self.root)],capture_output=True,text=True)
 def test_cli_match(self):r=self.cli();self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['review_count'],0)
 def test_cli_review(self):self.c['evidence']=[];self.assertEqual(self.cli().returncode,1)
 def test_cli_error(self):self.c['id']='';self.assertEqual(self.cli().returncode,2)
