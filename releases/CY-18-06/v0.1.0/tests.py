import copy,json,sys,unittest,subprocess
from pathlib import Path
from guardmetrics import evaluate,score
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_wilson_reference(self):
  p,l,h=score(4,20,.90)
  self.assertAlmostEqual(p,.2);self.assertAlmostEqual(l,.093118,places=5);self.assertAlmostEqual(h,.378377,places=5)
 def test_small(self):
  states={r['cohort']:r for r in evaluate(D)['results']}
  self.assertEqual(states['needs-more-trials']['issues'],['cohort_too_small'])
  self.assertEqual(states['uncertain']['issues'],['positive_lower_bound_below_minimum','negative_upper_bound_above_maximum'])
  self.assertEqual(states['review-ready']['status'],'meets_declared_bounds')
 def test_zero_or_all(self):
  self.assertAlmostEqual(score(0,100,.95)[1],0);self.assertGreater(score(0,100,.95)[2],0)
  self.assertLess(score(100,100,.95)[1],1);self.assertAlmostEqual(score(100,100,.95)[2],1)
 def test_denominator(self):self.assertIsNone(score(0,0,.95))
 def test_invalid_counts(self):
  x=copy.deepcopy(D);x['cohorts'][0]['flagged_negative']=101
  with self.assertRaises(ValueError):evaluate(x)
 def test_no_case_content(self):
  x=copy.deepcopy(D);x['cohorts'][0]['examples']=['not accepted']
  with self.assertRaises(ValueError):evaluate(x)
 def test_dup(self):
  with self.assertRaises(ValueError):evaluate(dict(D,cohorts=D['cohorts']*2))
 def test_cli_review(self):
  r=subprocess.run([sys.executable,'guardmetrics.py','example.json'],capture_output=True)
  self.assertEqual(r.returncode,1);self.assertEqual(json.loads(r.stdout),evaluate(D))
 def test_cli_pass(self):
  import tempfile
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'counts.json';p.write_text(json.dumps(dict(D,cohorts=D['cohorts'][:1])))
   self.assertTrue(json.loads(subprocess.check_output([sys.executable,'guardmetrics.py',str(p)]))['meets_all_declared_bounds'])
if __name__=='__main__':unittest.main()
