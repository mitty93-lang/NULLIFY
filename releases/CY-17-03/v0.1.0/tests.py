import json,sys,subprocess,unittest
from pathlib import Path
from maintenanceproof import inspect
D=json.loads(Path('example.json').read_text());S=D['sessions']
class T(unittest.TestCase):
 def test_example(self):self.assertEqual(inspect(D)['issue_counts'],{'outside_window':1,'overlap_same_vendor_cell':2,'recording_not_observed':1})
 def test_boundary(self):self.assertEqual(inspect(dict(D,sessions=[S[0]]))['issue_counts'],{})
 def test_pending(self):self.assertEqual(inspect(dict(D,sessions=[S[0]],permits=[dict(D['permits'][0],approval='pending')]))['issue_counts'],{'permit_not_approved':1})
 def test_missing(self):self.assertEqual(inspect(dict(D,sessions=[S[0]],permits=[]))['issue_counts'],{'permit_not_observed':1})
 def test_wrong_zone(self):self.assertEqual(inspect(dict(D,sessions=[dict(S[0],cell='other')]))['issue_counts'],{'permit_scope_differs':1})
 def test_touch(self):self.assertNotIn('overlap_same_vendor_cell',inspect(dict(D,sessions=[S[0],dict(S[1],start=S[0]['end'])]))['issue_counts'])
 def test_duplicate(self):
  with self.assertRaises(ValueError):inspect(dict(D,sessions=S*2))
 def test_inverted(self):
  with self.assertRaises(ValueError):inspect(dict(D,sessions=[dict(S[0],start=S[0]['end'])]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'maintenanceproof.py','example.json'])),inspect(D))
if __name__=='__main__':unittest.main()
