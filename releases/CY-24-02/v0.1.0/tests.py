import copy,json,unittest,sys,subprocess
from pathlib import Path
from walletdrill import readiness
D=json.loads(Path('example.json').read_text());R=D['drills'][0]
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(readiness(D)['counts'],{'all_recorded_checks_met':1,'review':2})
 def test_old(self):self.assertEqual(readiness(D)['wallets'][1]['issues'],['current_revision_drill_missing'])
 def test_witness(self):self.assertEqual(readiness(D)['wallets'][2]['issues'],['tabletop_only','independent_reviewers_missing'])
 def test_age(self):
  x=copy.deepcopy(D);x['drills'][0]['observed']='2026-12-06';self.assertIn('drill_expired',readiness(x)['wallets'][0]['issues'])
 def test_metadata_changed(self):
  x=copy.deepcopy(D);x['drills'][0]['public_metadata_sha256']='b'*64;self.assertIn('public_metadata_changed',readiness(x)['wallets'][0]['issues'])
 def test_latest_failure_controls(self):
  x=copy.deepcopy(D);x['drills'].append(dict(R,receipt='new',observed='2026-12-14',result='failed'));self.assertIn('drill_failed',readiness(x)['wallets'][0]['issues'])
 def test_no_secrets(self):
  with self.assertRaises(ValueError):readiness(dict(D,drills=[dict(R,seed='not-read')]))
 def test_ambiguous(self):
  with self.assertRaises(ValueError):readiness(dict(D,drills=[R,dict(R,receipt='other')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'walletdrill.py','example.json'])),readiness(D))
if __name__=='__main__':unittest.main()
