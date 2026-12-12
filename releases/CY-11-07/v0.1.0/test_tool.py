# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Development assistance: ChatGPT.
import datetime as dt, json, pathlib, subprocess, sys, tempfile, unittest
import certreview as m
class T(unittest.TestCase):
 @classmethod
 def setUpClass(c):
  c.tmp=tempfile.TemporaryDirectory();c.d=pathlib.Path(c.tmp.name);c.cert=c.d/'public.pem';subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-subj','/CN=local-test.invalid','-days','10','-keyout',str(c.d/'private.pem'),'-out',str(c.cert)],check=True,capture_output=True);c.now=dt.datetime.now(dt.timezone.utc)
 @classmethod
 def tearDownClass(c):c.tmp.cleanup()
 def test_valid(self):self.assertEqual(m.review(self.cert,self.now,1)['status'],'WITHIN_WINDOW')
 def test_renew(self):self.assertEqual(m.review(self.cert,self.now,30)['status'],'RENEW_SOON')
 def test_expired(self):self.assertEqual(m.review(self.cert,self.now+dt.timedelta(days=20),1)['status'],'EXPIRED')
 def test_future(self):self.assertEqual(m.review(self.cert,self.now-dt.timedelta(days=1),1)['status'],'NOT_YET_VALID')
 def test_fingerprint(self):self.assertEqual(len(m.review(self.cert,self.now,1)['sha256']),64)
 def test_key_rejected(self):
  with self.assertRaises(ValueError):m.review(self.d/'private.pem',self.now,1)
 def test_bundle_rejected(self):
  f=self.d/'bundle';f.write_bytes(self.cert.read_bytes()*2)
  with self.assertRaises(ValueError):m.review(f,self.now,1)
 def test_invalid(self):
  f=self.d/'bad';f.write_bytes(b'-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n')
  with self.assertRaises(ValueError):m.review(f,self.now,1)
 def test_cli(self):
  r=subprocess.run([sys.executable,m.__file__,str(self.cert),'--days','1'],capture_output=True,text=True);self.assertEqual(r.returncode,0);self.assertIn('Adam Joseph Rivers',r.stderr);self.assertEqual(json.loads(r.stdout)['certificates'][0]['status'],'WITHIN_WINDOW')
 def test_cli_warning(self):self.assertEqual(subprocess.run([sys.executable,m.__file__,str(self.cert)],capture_output=True).returncode,1)
 def test_cli_error(self):self.assertEqual(subprocess.run([sys.executable,m.__file__,str(self.d/'missing')],capture_output=True).returncode,2)
