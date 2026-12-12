# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import unittest,tempfile,pathlib,subprocess,sys,json
import bmcprotocol as m
class T(unittest.TestCase):
 def good(self):return {p:{'ProtocolEnabled':p=='HTTPS'} for p in m.PROTOCOLS}
 def test_good(self):self.assertEqual(m.assess(self.good())['status'],'NO_POLICY_FINDINGS')
 def test_http(self):d=self.good();d['HTTP']['ProtocolEnabled']=True;self.assertEqual(m.assess(d)['findings'][0]['protocol'],'HTTP')
 def test_ipmi(self):d=self.good();d['IPMI']['ProtocolEnabled']=True;self.assertEqual(m.assess(d)['status'],'REVIEW')
 def test_https(self):d=self.good();d['HTTPS']['ProtocolEnabled']=False;self.assertEqual(m.assess(d)['findings'][0]['protocol'],'HTTPS')
 def test_missing(self):self.assertEqual(m.assess({})['status'],'INCOMPLETE')
 def test_null(self):d=self.good();d['SNMP']=None;self.assertIn('SNMP',m.assess(d)['unknown'])
 def test_type(self):
  with self.assertRaises(ValueError):m.assess({'HTTP':{'ProtocolEnabled':'false'}})
 def test_object(self):
  with self.assertRaises(ValueError):m.assess({'HTTP':True})
 def test_resource(self):
  with self.assertRaises(ValueError):m.assess({'@odata.type':'#Other.v1.Other'})
 def cli(self,data):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'export.json';p.write_text(data);return subprocess.run([sys.executable,m.__file__,str(p)],capture_output=True,text=True)
 def test_cli(self):r=self.cli(json.dumps(self.good()));self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'NO_POLICY_FINDINGS')
 def test_cli_review(self):d=self.good();d['Telnet']['ProtocolEnabled']=True;self.assertEqual(self.cli(json.dumps(d)).returncode,1)
 def test_duplicate(self):self.assertEqual(self.cli('{"HTTP":{},"HTTP":{}}').returncode,2)
 def test_cli_incomplete(self):self.assertEqual(self.cli('{}').returncode,2)
