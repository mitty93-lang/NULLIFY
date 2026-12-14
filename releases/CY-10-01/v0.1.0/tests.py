import json,subprocess,sys,unittest
from pathlib import Path
from volumecover import report
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_boundary(self): self.assertEqual(report(D)['volumes'][0]['issues'],[])
 def test_stale(self): self.assertEqual(report(D)['volumes'][1]['issues'],['not_encrypted','backup_stale'])
 def test_unknown(self): self.assertEqual(report(D)['volumes'][2]['issues'],['encryption_unknown','backup_not_observed'])
 def test_counts(self): self.assertEqual(report(D)['volumes_to_review'],2)
 def test_duplicate(self):
  with self.assertRaises(ValueError): report(dict(D,volumes=D['volumes']*2))
 def test_wrong_type(self):
  with self.assertRaises(ValueError): report(dict(D,max_backup_age_days=True))
 def test_future(self):
  with self.assertRaises(ValueError): report(dict(D,volumes=[dict(D['volumes'][0],latest_backup='2026-12-15')]))
 def test_malformed_date(self):
  with self.assertRaises(ValueError): report(dict(D,as_of='20261214'))
 def test_order(self): self.assertEqual(report(D),report(dict(D,volumes=D['volumes'][::-1])))
 def test_cli(self): self.assertEqual(json.loads(subprocess.check_output([sys.executable,'volumecover.py','example.json'])),report(D))
 def test_scale(self): self.assertEqual(report(dict(D,volumes=[dict(D['volumes'][0],volume=str(i)) for i in range(10000)]))['volumes_checked'],10000)
if __name__=='__main__':unittest.main()
