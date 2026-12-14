import json,sys,subprocess,unittest
from pathlib import Path
from profilegauge import compare
B=Path('example.xml').read_bytes();P=json.loads(Path('policy.json').read_text())
class T(unittest.TestCase):
 def test_match(self):self.assertEqual(compare(B,P)['status'],'matches_declared_policy')
 def test_omit_names(self):self.assertNotIn('internal-demo-name',json.dumps(compare(B,P)))
 def test_mode(self):self.assertIn('connectionMode_outside_policy',compare(B.replace(b'manual',b'auto'),P)['issues'])
 def test_wlan_version(self):
  with self.assertRaises(ValueError):compare(B.replace(b'profile/v1',b'profile/v5'),P)
 def test_mixed_namespace(self):self.assertIn('transitionMode_not_recorded',compare(B.replace(b'https://',b'http://'),P)['issues'])
 def test_missing_not_false(self):self.assertIn('useOneX_not_recorded',compare(B.replace(b'<useOneX>true</useOneX>',b''),dict(P,useOneX=False))['issues'])
 def test_shared_key_refused(self):
  with self.assertRaises(ValueError):compare(B.replace(b'</security>',b'<sharedKey/></security>'),P)
 def test_dtd_refused(self):
  with self.assertRaises(ValueError):compare(b'<!DOCTYPE WLANProfile>'+B,P)
 def test_duplicates(self):
  with self.assertRaises(ValueError):compare(B.replace(b'<useOneX>true</useOneX>',b'<useOneX>true</useOneX><useOneX>false</useOneX>'),P)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'profilegauge.py','policy.json','example.xml'])),compare(B,P))
if __name__=='__main__':unittest.main()
