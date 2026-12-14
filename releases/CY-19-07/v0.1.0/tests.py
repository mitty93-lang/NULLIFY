import copy,json,unittest,sys,subprocess
from pathlib import Path
from exithandoff import queue
D=json.loads(Path('example.json').read_text());R=D['receipts'][0]
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(queue(D)['counts'],{'no_owner_registered':1,'overdue_evidence_missing':1,'removed_on_time':1})
 def test_receipt_before_exit_not_evidence(self):
  self.assertIsNone(next(x for x in queue(D)['work'] if x['grant']=='g2')['receipt'])
 def test_later_state(self):
  x=copy.deepcopy(D);x['receipts'].append(dict(R,state='present',receipt='later',observed='2026-12-14T02:00:00Z'))
  self.assertIn('overdue_present',queue(x)['counts'])
 def test_late_removal(self):
  x=copy.deepcopy(D);x['receipts'][0]['observed']='2026-12-14T01:00:01Z';self.assertIn('removed_after_deadline',queue(x)['counts'])
 def test_scheduled(self):
  x=copy.deepcopy(D);x['departures'][0]['offboarding']='2026-12-15T00:00:00Z';self.assertEqual(queue(x)['counts'],{'scheduled_departure':3})
 def test_duplicate(self):
  with self.assertRaises(ValueError):queue(dict(D,receipts=D['receipts']*2))
 def test_unknown_assignment(self):
  with self.assertRaises(ValueError):queue(dict(D,receipts=[dict(R,grant='missing')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'exithandoff.py','example.json'])),queue(D))
if __name__=='__main__':unittest.main()
