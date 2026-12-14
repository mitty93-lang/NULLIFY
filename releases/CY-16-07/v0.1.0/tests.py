import copy,json,sys,subprocess,unittest
from pathlib import Path
from sampleverdict import assess
D=json.loads(Path('example.json').read_text())
def checked(**x):return dict(stratum='access',id='rec1',reviewer='audit',reviewed='2026-12-14',sample_sha256=assess(D)['sample_sha256'],evidence_sha256='b'*64,decision='pass')|x
class T(unittest.TestCase):
 def state(self,**x):return assess(dict(D,reviews=[checked(**x)]))['strata']['access']
 def test_bootstrap(self):self.assertEqual(assess(D)['strata']['access']['counts'],{'missing_review':1})
 def test_pass(self):self.assertEqual(self.state()['status'],'ready')
 def test_finding(self):self.assertEqual(self.state(decision='finding')['status'],'follow_up')
 def test_shortfall(self):self.assertEqual(assess(D)['strata']['backup']['status'],'follow_up')
 def test_self_review(self):self.assertEqual(self.state(reviewer='owner')['counts'],{'owner_not_independent':1})
 def test_stale(self):self.assertEqual(self.state(sample_sha256='c'*64)['counts'],{'sample_mismatch':1})
 def test_unselected(self):
  with self.assertRaises(ValueError):self.state(id='not-selected')
 def test_bad_count(self):
  d=copy.deepcopy(D);d['sample']['strata']['access']['shortfall']=2
  with self.assertRaises(ValueError):assess(d)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'sampleverdict.py','example.json'])),assess(D))
if __name__=='__main__':unittest.main()
