import copy,json,sys,unittest,subprocess
from pathlib import Path
from datashelter import posture
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_combined(self):self.assertEqual(posture(D)['counts'],{'renew_evidence':1,'review_sensitive_location':1})
 def test_age(self):self.assertEqual(posture(dict(D,max_age_days=0))['datasets'][0]['classification_evidence'],'stale')
 def test_snapshot(self):
  d=copy.deepcopy(D);d['locations'][0]['snapshot']='week2';self.assertEqual(posture(d)['datasets'][0]['classification_evidence'],'missing')
 def test_account_key(self):
  d=copy.deepcopy(D);d['locations'][0]['provider']='beta';self.assertEqual(posture(d)['datasets'][0]['cloud_issues'],['account_evidence_missing'])
 def test_bad_count(self):
  d=copy.deepcopy(D);d['scans'][0]['report']['matched_cells']=5
  with self.assertRaises(ValueError):posture(d)
 def test_no_columns(self):self.assertNotIn('email_like',json.dumps(posture(D)))
 def test_future(self):
  d=copy.deepcopy(D);d['scans'][0]['scanned']='2026-12-15'
  with self.assertRaises(ValueError):posture(d)
 def test_duplicates(self):
  with self.assertRaises(ValueError):posture(dict(D,scans=D['scans']*2))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'datashelter.py','example.json'])),posture(D))
if __name__=='__main__':unittest.main()
