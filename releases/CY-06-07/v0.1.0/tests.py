import copy,json,sys,subprocess,unittest
from pathlib import Path
from trainingreceipt import review
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(review(D)['counts'],{'overdue':1,'passed_on_time':1,'unscheduled_capacity':1})
 def test_wrong_session(self):self.assertEqual(review(D)['out_of_roster_records'],[{'record':'wrong','reason':'different_session'}])
 def test_late(self):
  d=copy.deepcopy(D);d['completions'][0]['completed']='2026-12-14';self.assertEqual(review(d)['counts']['passed_after_due'],1)
 def test_attended_not_passed(self):
  d=copy.deepcopy(D);d['completions'][0]['result']='attended';self.assertEqual(review(d)['counts']['not_passed'],1)
 def test_duplicate_result(self):
  d=copy.deepcopy(D);d['completions'].append(dict(d['completions'][0],id='alternate'))
  with self.assertRaises(ValueError):review(d)
 def test_due_today(self):self.assertEqual(review(dict(D,as_of='2026-12-13'))['counts']['pending'],1)
 def test_date_future(self):
  with self.assertRaises(ValueError):review(dict(D,as_of='2026-12-12'))
 def test_missing_due(self):
  with self.assertRaises(ValueError):review(dict(D,due={}))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'trainingreceipt.py','example.json'])),review(D))
if __name__=='__main__':unittest.main()
