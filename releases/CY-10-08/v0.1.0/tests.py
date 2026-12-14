import copy,json,sys,subprocess,unittest
from pathlib import Path
from consentroster import reconcile
D=json.loads(Path('example.json').read_text());G=D['grants'][0]
class T(unittest.TestCase):
 def test_summary(self):self.assertEqual(reconcile(D)['issue_counts'],{'app_not_approved':1,'review_expired':1,'scopes_outside_approval':1,'tenant_not_in_posture':1,'tenant_posture_stale':1})
 def test_scope_privacy(self):self.assertNotIn('files.write',json.dumps(reconcile(D)))
 def test_exact(self):self.assertEqual(reconcile(dict(D,grants=[dict(G,scopes=['reports.read'])]))['grants'][0]['unapproved_scope_count'],0)
 def test_expiry_boundary(self):
  d=copy.deepcopy(D);d['policy'][0]['review_expires']=d['as_of'];self.assertNotIn('review_expired',reconcile(d)['issue_counts'])
 def test_inactive(self):self.assertEqual(reconcile(dict(D,grants=[dict(G,active=False)]))['grants'],[])
 def test_dupe(self):
  with self.assertRaises(ValueError):reconcile(dict(D,grants=D['grants']*2))
 def test_wrong_date(self):
  with self.assertRaises(ValueError):reconcile(dict(D,as_of='2026-12-13'))
 def test_order(self):self.assertEqual(reconcile(D),reconcile(dict(D,grants=D['grants'][::-1])))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'consentroster.py','example.json'])),reconcile(D))
if __name__=='__main__':unittest.main()
