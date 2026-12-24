import copy,json,sys,subprocess,unittest
from pathlib import Path
from procureweave import rank
D=json.loads(Path('example.json').read_text())
def item(k,d=D):return next(x for x in rank(d)['offers'] if x['offer']==k)
class T(unittest.TestCase):
 def test_bounds(self):self.assertEqual((item('alpha')['weighted_score_min'],item('alpha')['weighted_score_max']),('54','94'))
 def test_guarantee(self):self.assertEqual(item('alpha')['strictly_above_eligible_count'],1)
 def test_eligible(self):self.assertEqual(rank(D)['eligible_count'],2)
 def test_missing_required(self):self.assertEqual(item('blocked')['blocked_by'],[{'criterion':'audit-logs','reason':'required_evidence_missing'}])
 def test_required_failed(self):
  d=copy.deepcopy(D);d['offers'][0]['evidence'][0]['score']=59
  self.assertEqual(item('alpha',d)['blocked_by'][0]['reason'],'required_minimum_not_met')
 def test_equal_not_above(self):
  d=copy.deepcopy(D);d['offers'][1]['evidence'][1]['score']=45
  self.assertEqual(item('alpha',d)['strictly_above_eligible_count'],0)
 def test_duplicate_score(self):
  d=copy.deepcopy(D);d['offers'][0]['evidence']*=2
  with self.assertRaises(ValueError):rank(d)
 def test_fraction(self):
  d=copy.deepcopy(D);d['criteria'][0]['weight']=5
  self.assertEqual(item('alpha',d)['weighted_score_min'],'450/7')
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'procureweave.py','example.json'])),rank(D))
if __name__=='__main__':unittest.main()
