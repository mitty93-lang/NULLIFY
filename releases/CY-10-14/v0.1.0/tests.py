import json,sys,subprocess,unittest
from pathlib import Path
from cloudroster import reconcile
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_join_key(self):self.assertEqual(len([x for x in reconcile(D)['accounts'] if x['account']=='shared']),3)
 def test_unknown(self):self.assertEqual(reconcile(D)['issue_counts']['unregistered'],1)
 def test_logging(self):self.assertEqual(reconcile(D)['issue_counts']['logging_disabled'],1)
 def test_missing_owner(self):self.assertEqual(reconcile(D)['issue_counts']['owner_not_observed'],1)
 def test_partial(self):self.assertEqual(reconcile(D)['issue_counts']['not_evaluable_partial_snapshot'],1)
 def test_absent_provider(self):self.assertEqual(reconcile(D)['issue_counts']['provider_snapshot_missing'],1)
 def test_complete_absence(self):self.assertEqual(reconcile(dict(D,clouds=[dict(D['clouds'][1],complete=True)]))['issue_counts']['account_not_observed'],1)
 def test_duplicate(self):
  with self.assertRaises(ValueError):reconcile(dict(D,registry=D['registry']*2))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'cloudroster.py','example.json'])),reconcile(D))
if __name__=='__main__':unittest.main()
