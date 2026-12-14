import copy,json,sys,subprocess,unittest
from pathlib import Path
from grantledger import audit
D=json.loads(Path('example.json').read_text());A=D['assignments'][0];R=D['register'][0]
class T(unittest.TestCase):
 def result(self,**kw):return audit(dict(D,assignments=[dict(A,**kw)]))['assignments'][0]
 def test_good(self):self.assertEqual(self.result()['decision'],'matches_register')
 def test_outlives(self):self.assertEqual(self.result(effective_until='2026-12-17')['issues'],['assignment_outlives_approval'])
 def test_owner_exclusion(self):self.assertIn('insufficient_independent_reviewers',self.result(reviewers=['case-team','assistant'])['issues'])
 def test_no_registered(self):self.assertIn('no_registered_permission',self.result(operation='send')['issues'])
 def test_receipt(self):self.assertIn('approval_reference_differs',self.result(approval='different')['issues'])
 def test_effect(self):self.assertIn('effect_differs',self.result(effect='read')['issues'])
 def test_expiry(self):self.assertIn('assignment_expired',self.result(effective_until='2026-12-13')['issues'])
 def test_wildcard(self):
  with self.assertRaises(ValueError):self.result(operation='*')
 def test_duplicate(self):
  with self.assertRaises(ValueError):audit(dict(D,register=[R,R]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'grantledger.py','example.json'])),audit(D))
 def test_scale(self):self.assertEqual(len(audit(dict(D,assignments=[dict(A,id=str(i)) for i in range(5000)]))['assignments']),5000)
if __name__=='__main__':unittest.main()
