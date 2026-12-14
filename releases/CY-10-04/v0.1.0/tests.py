import copy,json,sys,subprocess,unittest
from pathlib import Path
from entitlementwindow import review
D=json.loads(Path('example.json').read_text());G=D['grants'][0];W=D['windows'][0]
class T(unittest.TestCase):
 def test_states(self):self.assertEqual(review(D)['counts'],{'account_evidence_incomplete':1,'activity_observed':1,'candidate_dormant':1,'protected_manual_review':1})
 def test_cut(self):self.assertEqual(review(D)['window_start'],'2026-12-08')
 def test_partial(self):self.assertEqual(review(dict(D,windows=[dict(W,complete=False)],grants=[G]))['counts'],{'usage_evidence_incomplete':1})
 def test_input_window_end(self):self.assertEqual(review(dict(D,windows=[dict(W,end='2026-12-13')],grants=[G]))['counts'],{'usage_evidence_incomplete':1})
 def test_recent(self):self.assertEqual(review(dict(D,grants=[dict(G,assigned='2026-12-09')]))['counts'],{'recent_assignment':1})
 def test_missing_provider(self):self.assertEqual(review(dict(D,grants=[dict(G,provider='unknown')]))['counts'],{'account_evidence_incomplete':1})
 def test_dup(self):
  with self.assertRaises(ValueError):review(dict(D,grants=[G,G]))
 def test_future(self):
  with self.assertRaises(ValueError):review(dict(D,grants=[dict(G,last_used='2026-12-15')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'entitlementwindow.py','example.json'])),review(D))
 def test_scale(self):self.assertEqual(review(dict(D,grants=[dict(G,grant=str(i)) for i in range(5000)]))['counts'],{'candidate_dormant':5000})
if __name__=='__main__':unittest.main()
