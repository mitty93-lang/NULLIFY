import copy,json,sys,subprocess,unittest
from pathlib import Path
from disclosureclock import reconcile
D=json.loads(Path('example.json').read_text());E=D['events']
class T(unittest.TestCase):
 def test_summary(self):self.assertEqual(reconcile(D)['deadline_counts'],{'completed_on_time':1,'overdue':1})
 def test_next(self):self.assertEqual(reconcile(D)['cases'][0]['next'],'triaged')
 def test_wrong(self):self.assertEqual(reconcile(D)['cases'][0]['unaccepted_events'],['wrong'])
 def test_pending_boundary(self):self.assertEqual(reconcile(dict(D,as_of='2026-12-14T05:00:00Z'))['deadline_counts']['pending'],1)
 def test_late(self):
  d=copy.deepcopy(D);d['events'][-1].update(phase='triaged',time='2026-12-14T05:00:01Z');self.assertEqual(reconcile(d)['deadline_counts']['completed_late'],1)
 def test_no_details(self):
  with self.assertRaises(ValueError):reconcile(dict(D,events=[dict(E[0],payload='private')]))
 def test_duplicate(self):
  with self.assertRaises(ValueError):reconcile(dict(D,events=E+E))
 def test_same_time(self):
  with self.assertRaises(ValueError):reconcile(dict(D,events=[E[0],dict(E[1],time=E[0]['time'])]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'disclosureclock.py','example.json'])),reconcile(D))
if __name__=='__main__':unittest.main()
