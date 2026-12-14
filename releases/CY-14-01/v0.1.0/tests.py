import json,sys,subprocess,unittest
from pathlib import Path
from bulletinqueue import reconcile
D=json.loads(Path('example.json').read_text());B=D['bulletins'];A=D['acknowledgments']
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(reconcile(D)['totals'],{'changed':1,'new':1,'withdrawn':1})
 def test_new_revision(self):self.assertEqual(reconcile(D)['notices'][0]['action_ref'],'internal/action2')
 def test_withdrawn_no_action(self):self.assertIsNone(reconcile(D)['notices'][1]['action_ref'])
 def test_exact_dedupe(self):self.assertEqual(reconcile(D),reconcile(dict(D,bulletins=B+B)))
 def test_conflicting(self):
  with self.assertRaises(ValueError):reconcile(dict(D,bulletins=B+[dict(B[0],status='withdrawn')]))
 def test_older_revision_date(self):
  with self.assertRaises(ValueError):reconcile(dict(D,bulletins=[B[0],dict(B[1],issued='2026-12-11')]))
 def test_unfounded_ack(self):
  with self.assertRaises(ValueError):reconcile(dict(D,acknowledgments=[dict(A[0],revision=3)]))
 def test_fully_acknowledged(self):self.assertEqual(reconcile(dict(D,acknowledgments=[dict(A[0],revision=2,recorded='2026-12-13')]))['totals']['acknowledged'],1)
 def test_order(self):self.assertEqual(reconcile(D),reconcile(dict(D,bulletins=B[::-1])))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'bulletinqueue.py','example.json'])),reconcile(D))
if __name__=='__main__':unittest.main()
