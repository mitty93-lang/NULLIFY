import json,sys,subprocess,unittest
from pathlib import Path
from deskguard import handoff
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_combined(self):self.assertEqual(handoff(D)['summary']['combined_cases'],1)
 def test_next(self):self.assertEqual(handoff(D)['cases'][0]['next_recovery_step'],'sessions_reviewed')
 def test_orphan(self):self.assertEqual(handoff(D)['unlinked_payment_reviews'][0]['request'],'s')
 def test_not_inferred(self):self.assertEqual(handoff(dict(D,links=[]))['summary']['combined_cases'],0)
 def test_link_dupe(self):
  with self.assertRaises(ValueError):handoff(dict(D,links=D['links']*2))
 def test_stale_link(self):
  with self.assertRaises(ValueError):handoff(dict(D,links=[dict(request='r',case='missing')]))
 def test_clean(self):self.assertNotIn('clean',json.dumps(handoff(D)))
 def test_closed_payment_stays(self):
  z=dict(D['restorations']['cases'][0],open=False,next_stage=None,state='closed');r=handoff(dict(D,restorations={'cases':[z]}))
  self.assertEqual(r['cases'][0]['priority'],'single_workstream')
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'deskguard.py','example.json'])),handoff(D))
if __name__=='__main__':unittest.main()
