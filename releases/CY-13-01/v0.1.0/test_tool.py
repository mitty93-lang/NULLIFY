# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import unittest,tempfile,pathlib,subprocess,sys,json
import assetreview as m
class Test(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.t.name);self.a=self.p/'a.csv';self.b=self.p/'b.csv';self.header='asset_id,kind,owner,criticality\n';self.a.write_text(self.header+'a,server,IT,high\n');self.b.write_text(self.a.read_text())
 def tearDown(self):self.t.cleanup()
 def runreview(self):return m.review(m.load(self.a),m.load(self.b))
 def test_same(self):self.assertFalse(self.runreview()['review_required'])
 def test_added(self):self.b.write_text(self.a.read_text()+'b,laptop,IT,low\n');self.assertEqual(self.runreview()['added'],['b'])
 def test_missing(self):self.b.write_text(self.header);self.assertEqual(self.runreview()['missing'],['a'])
 def test_changed(self):self.b.write_text(self.header+'a,server,Finance,high\n');self.assertEqual(self.runreview()['changed'][0]['fields'],['owner'])
 def test_incomplete(self):self.b.write_text(self.header+'a,server,,high\n');self.assertEqual(self.runreview()['incomplete'][0]['fields'],['owner'])
 def test_duplicate(self):self.b.write_text(self.a.read_text()+'a,server,IT,high\n');self.assertRaises(ValueError,m.load,self.b)
 def test_header(self):self.b.write_text('asset_id,kind\na,server\n');self.assertRaises(ValueError,m.load,self.b)
 def test_cli(self):r=subprocess.run([sys.executable,m.__file__,str(self.a),str(self.b)],capture_output=True,text=True);self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertFalse(json.loads(r.stdout)['review_required'])
 def test_cli_change(self):self.b.write_text(self.header);r=subprocess.run([sys.executable,m.__file__,str(self.a),str(self.b)],capture_output=True,text=True);self.assertEqual(r.returncode,1)
 def test_cli_error(self):self.b.write_text('invalid');r=subprocess.run([sys.executable,m.__file__,str(self.a),str(self.b)],capture_output=True,text=True);self.assertEqual(r.returncode,2)
