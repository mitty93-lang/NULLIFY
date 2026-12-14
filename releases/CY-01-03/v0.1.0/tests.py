import json,sys,subprocess,unittest,shutil
from pathlib import Path
from attestanchor import assess
P=Path('example-policy.json');M=Path('example-statement.json');K=Path('example-public.pem');S=Path('example-signature.hex')
p=json.loads(P.read_text());m=M.read_bytes();k=K.read_bytes();s=S.read_bytes()
class T(unittest.TestCase):
 def call(self,policy=p,statement=m,key=k,signature=s):return assess(policy,statement,key,signature,shutil.which('openssl'))
 def test_verifies(self):self.assertTrue(self.call()['verified'])
 def test_pin(self):self.assertEqual(self.call(policy=dict(p,key_sha256='0'*64))['checks_failed'],['public_key_pin_mismatch'])
 def test_challenge(self):self.assertEqual(self.call(policy=dict(p,challenge='0'*64))['checks_failed'],['challenge_mismatch'])
 def test_measurement(self):self.assertEqual(self.call(policy=dict(p,expected_measurement='0'*64))['checks_failed'],['measurement_mismatch'])
 def test_expired(self):self.assertEqual(self.call(policy=dict(p,now='2026-12-14T10:10:01Z'))['checks_failed'],['outside_freshness_window'])
 def test_boundary(self):self.assertTrue(self.call(policy=dict(p,now='2026-12-14T10:10:00Z'))['verified'])
 def test_tamper_bytes(self):self.assertEqual(self.call(statement=m+b' ')['checks_failed'],['signature_rejected'])
 def test_wrong_signature(self):self.assertFalse(self.call(signature=b'0'*128)['verified'])
 def test_wrong_key_format(self):
  with self.assertRaises(ValueError):self.call(key=b'sample')
 def test_cli(self):
  r=subprocess.run([sys.executable,'attestanchor.py',str(P),str(M),str(K),str(S)],capture_output=True,check=True)
  self.assertTrue(json.loads(r.stdout)['verified'])
if __name__=='__main__':unittest.main()
