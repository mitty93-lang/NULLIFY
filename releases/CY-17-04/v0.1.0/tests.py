import copy,json,subprocess,sys,unittest
from pathlib import Path
from sequenceledger import pairs
D=json.loads(Path('example.json').read_text());E=D['events']
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(pairs(D)['counts'],{'outside_roundtrip_budget':1,'paired':1,'request_not_observed':1,'response_not_observed':1})
 def test_budget_boundary(self):self.assertEqual(next(x for x in pairs(D)['exchanges'] if x['state']=='paired')['duration_ms'],100)
 def test_protocol_profile(self):self.assertEqual(pairs(D)['latencies'][0]['p95_ms'],250)
 def test_error_retained(self):self.assertEqual(next(x for x in pairs(D)['exchanges'] if x['state']=='outside_roundtrip_budget')['response_result'],'error')
 def test_bad_clock(self):
  x=copy.deepcopy(D);x['events'][1]['observed']='2026-12-14T00:59:59.999Z'
  self.assertEqual(pairs(x)['counts']['response_precedes_request'],1)
 def test_duplicates(self):
  with self.assertRaises(ValueError):pairs(dict(D,events=E+E))
 def test_disallow_payload(self):
  with self.assertRaises(ValueError):pairs(dict(D,events=[dict(E[0],payload='not accepted')]))
 def test_order(self):self.assertEqual(pairs(D),pairs(dict(D,events=E[::-1])))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'sequenceledger.py','example.json'])),pairs(D))
 def test_scale(self):self.assertEqual(pairs(dict(D,events=[dict(E[0],exchange=str(i)) for i in range(5000)]))['counts']['response_not_observed'],5000)
if __name__=='__main__':unittest.main()
