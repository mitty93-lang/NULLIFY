import json,sys,subprocess,unittest
from pathlib import Path
from controldispatch import triage
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(triage(D)['counts'],{'assigned':1,'overdue':1,'unassigned':1})
 def test_order(self):self.assertEqual([r['state'] for r in triage(D)['work']],['unassigned','overdue','assigned'])
 def test_feed_counts(self):self.assertEqual(triage(D)['work'][-1]['observations'],2)
 def test_future(self):
  with self.assertRaises(ValueError):triage(dict(D,feeds={'log':{'observed':0,'missing':['2026-12-15T00:00:00Z']}}))
 def test_stale(self):
  with self.assertRaises(ValueError):triage(dict(D,volume=dict(D['volume'],as_of='2026-12-13')))
 def test_owner(self):
  with self.assertRaises(ValueError):triage(dict(D,owners={'unsupported':{'owner':'u','due':'2026-12-14'}}))
 def test_totals(self):
  with self.assertRaises(ValueError):triage(dict(D,volume=dict(D['volume'],volumes_to_review=0)))
 def test_dupe(self):
  with self.assertRaises(ValueError):triage(dict(D,feeds={'log':{'observed':0,'missing':['2026-12-14T00:00:00Z']*2}}))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'controldispatch.py','example.json'])),triage(D))
 def test_scale(self):
  rows=[dict(D['volume']['volumes'][0],volume=str(i)) for i in range(3000)]
  self.assertEqual(len(triage(dict(D,volume=dict(D['volume'],volumes=rows,volumes_checked=3000,volumes_to_review=3000)))['work']),6001)
if __name__=='__main__':unittest.main()
