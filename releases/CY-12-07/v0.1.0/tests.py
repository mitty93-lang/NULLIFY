import json,sys,subprocess,unittest,copy
from pathlib import Path
from servicepulse import score
D=json.loads(Path('example.json').read_text())
def first(d=D):return score(d)['series'][0]
class T(unittest.TestCase):
 def test_above(self):self.assertEqual(first()['state'],'above_band')
 def test_outlier_robust(self):self.assertEqual(first()['median'],10)
 def test_incomplete(self):self.assertEqual(score(D)['series'][1]['state'],'incomplete_observation')
 def test_insufficient(self):self.assertEqual(score(D)['series'][2]['state'],'insufficient_history')
 def test_threshold(self):
  d=copy.deepcopy(D);d['today'][0]['count']=13;self.assertEqual(first(d)['state'],'inside_band')
 def test_below(self):
  d=copy.deepcopy(D);d['today'][0]['count']=5;self.assertEqual(first(d)['state'],'below_band')
 def test_cut(self):self.assertEqual(first(dict(D,policy=dict(D['policy'],max_age_days=5)))['state'],'insufficient_history')
 def test_duplicate(self):
  with self.assertRaises(ValueError):score(dict(D,history=D['history']*2))
 def test_half_integer(self):
  d=copy.deepcopy(D);d['history'].append(dict(d['history'][0],date='2026-12-06',count=11))
  self.assertEqual(first(d)['median'],'21/2')
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'servicepulse.py','example.json'])),score(D))
if __name__=='__main__':unittest.main()
