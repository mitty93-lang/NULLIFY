import json,sys,subprocess,unittest
from pathlib import Path
from mergerregistry import compare
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(compare(D)['counts'],{'decision_matches':1,'incoming_only':1,'primary_only':1})
 def test_case(self):self.assertEqual(compare(D)['domains'][-1]['target_owner'],'shared')
 def test_service(self):self.assertTrue(compare(D)['domains'][-1]['service_changed'])
 def test_no_decision(self):self.assertEqual(compare(dict(D,decisions=[]))['counts']['unresolved_collision'],1)
 def test_mismatch(self):self.assertEqual(compare(dict(D,decisions=[dict(D['decisions'][0],incoming_owner='else')]))['counts']['decision_stale'],1)
 def test_dupe(self):
  with self.assertRaises(ValueError):compare(dict(D,incoming=D['incoming']*2))
 def test_date(self):
  with self.assertRaises(ValueError):compare(dict(D,decisions=[dict(D['decisions'][0],expires='2027-02-30')]))
 def test_permutation(self):self.assertEqual(compare(D),compare(dict(D,primary=D['primary'][::-1],incoming=D['incoming'][::-1])))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'mergerregistry.py','example.json'])),compare(D))
if __name__=='__main__':unittest.main()
