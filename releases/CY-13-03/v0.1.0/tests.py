import copy,json,sys,subprocess,unittest
from pathlib import Path
from remediationdelta import review
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_states(self):self.assertEqual(review(D)['counts'],{'absent_without_confirmation':1,'fix_verified':1,'incomplete_current_coverage':1,'new_observation':1,'still_observed':1})
 def test_disagreement(self):
  x=copy.deepcopy(D);x['verification'][0]['finding']='record-a'
  self.assertIn('contradictory_evidence',review(x)['counts'])
 def test_partial_never_closed(self):
  x=copy.deepcopy(D);x['current']['assets'][0]['coverage']='partial'
  self.assertNotIn('fix_verified',review(x)['counts'])
 def test_sorted(self):self.assertEqual(review(D)['results'][0]['finding'],'record-a')
 def test_same_day(self):
  x=copy.deepcopy(D);x['current']['date']=x['baseline']['date']
  with self.assertRaises(ValueError):review(x)
 def test_receipt_after_snapshot(self):
  x=copy.deepcopy(D);x['verification'][0]['verified']='2026-12-15'
  with self.assertRaises(ValueError):review(x)
 def test_duplicate(self):
  x=copy.deepcopy(D);x['baseline']['findings']*=2
  with self.assertRaises(ValueError):review(x)
 def test_no_payload(self):
  x=copy.deepcopy(D);x['baseline']['findings'][0]['description']='not accepted'
  with self.assertRaises(ValueError):review(x)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'remediationdelta.py','example.json'])),review(D))
if __name__=='__main__':unittest.main()
