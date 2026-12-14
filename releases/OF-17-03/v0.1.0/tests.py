import copy,json,sys,subprocess,unittest
from pathlib import Path
from planttriage import triage
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_flags(self):self.assertEqual(triage(D)['reason_counts'],{'collector_or_clock_review':1,'error_responses_observed':1,'p95_above_budget':1})
 def test_owner(self):self.assertEqual(triage(D)['routes'][0]['owner'],'line-ops')
 def test_small_sample(self):
  x=copy.deepcopy(D);x['routes'][0]['min_valid_pairs']=3;o=triage(x)['reason_counts'];self.assertIn('latency_sample_too_small',o);self.assertNotIn('p95_above_budget',o)
 def test_unassigned(self):self.assertIn('no_assigned_owner',triage(dict(D,routes=[]))['reason_counts'])
 def test_absence(self):
  x=copy.deepcopy(D);x['routes'][0]['segment']='unused';self.assertIn('no_observations',triage(x)['reason_counts'])
 def test_percentile(self):
  x=copy.deepcopy(D);x['ledger']['latencies'][0]['p95_ms']=249
  with self.assertRaises(ValueError):triage(x)
 def test_bad_count(self):
  x=copy.deepcopy(D);x['ledger']['counts']['paired']=2
  with self.assertRaises(ValueError):triage(x)
 def test_dup(self):
  x=copy.deepcopy(D);x['ledger']['exchanges']*=2
  with self.assertRaises(ValueError):triage(x)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'planttriage.py','example.json'])),triage(D))
if __name__=='__main__':unittest.main()
