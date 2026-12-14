import json,sys,subprocess,unittest
from pathlib import Path
from resolverroster import review
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_mapped(self):self.assertEqual(review(D)['devices']['alpha']['approved_count'],2)
 def test_drift(self):self.assertEqual(review(D)['devices']['beta']['unapproved'],['192.0.2.11'])
 def test_review_count(self):self.assertEqual(review(D)['review_count'],1)
 def test_unknown_transport(self):self.assertTrue(review(dict(D,devices=[dict(D['devices'][0],encrypted_transport='unknown')]))['devices']['alpha']['review'])
 def test_bad_address(self):
  for bad in ('resolver.example','fe80::1%x','192.0.2.1/24'):
   with self.subTest(bad=bad),self.assertRaises(ValueError):review(dict(D,approved=[bad]))
 def test_dup_device(self):
  with self.assertRaises(ValueError):review(dict(D,devices=D['devices']*2))
 def test_no_servers(self):
  with self.assertRaises(ValueError):review(dict(D,devices=[dict(D['devices'][0],servers=[])]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'resolverroster.py','example.json'])),review(D))
 def test_scale(self):self.assertEqual(review(dict(D,devices=[dict(D['devices'][1],id=str(i)) for i in range(4000)]))['review_count'],4000)
if __name__=='__main__':unittest.main()
