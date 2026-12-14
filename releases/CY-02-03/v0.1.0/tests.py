import json,sys,unittest,subprocess,copy
from pathlib import Path
from containreceipt import ledger
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_status(self):self.assertEqual(ledger(D)['counts'],{'contradictory_observed_state':1,'observed_match':1})
 def test_supersession(self):self.assertEqual(ledger(D)['orders'][0]['out_of_scope_receipts'],['late-original'])
 def test_stale_does_not_change_end_state(self):self.assertEqual(ledger(D)['orders'][0]['receipt'],'match')
 def test_late(self):
  d=copy.deepcopy(D);d['observations'][0]['observed']='2026-12-14T03:05:01Z'
  self.assertIn('observed_match_late',ledger(d)['counts'])
 def test_wrong_host(self):
  d=copy.deepcopy(D);d['observations'][0]['endpoint']='other'
  self.assertEqual(ledger(d)['orders'][0]['state'],'no_relevant_observation')
 def test_missing(self):self.assertEqual(ledger(dict(D,observations=[]))['counts'],{'no_relevant_observation':2})
 def test_simultaneous(self):
  d=copy.deepcopy(D);d['orders'][1]['requested']=d['orders'][0]['requested']
  with self.assertRaises(ValueError):ledger(d)
 def test_dupe(self):
  with self.assertRaises(ValueError):ledger(dict(D,observations=D['observations']*2))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'containreceipt.py','example.json'])),ledger(D))
if __name__=='__main__':unittest.main()
