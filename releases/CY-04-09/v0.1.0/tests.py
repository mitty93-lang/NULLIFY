import json,unittest,sys,subprocess
from pathlib import Path
from workloadrenewal import govern
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_rank(self):self.assertEqual([r['reason'] for r in govern(D)['tasks']],['orphaned_credential','credential_active_identity_disabled','expired','owner_missing','expiring','expiry_not_recorded','no_active_credential_in_export'])
 def test_threshold(self):self.assertEqual(next(r for r in govern(D)['tasks'] if r['reason']=='expiring')['days_to_expiry'],7)
 def test_active(self):self.assertEqual(govern(D)['tracked_active_per_identity']['retired-etl'],1)
 def test_inactive(self):self.assertEqual(govern(dict(D,credentials=[dict(D['credentials'][0],active=False)]))['tracked_active_per_identity']['billing-job'],0)
 def test_duplicate(self):
  with self.assertRaises(ValueError):govern(dict(D,credentials=D['credentials']*2))
 def test_no_material(self):
  with self.assertRaises(ValueError):govern(dict(D,credentials=[dict(D['credentials'][0],private_key='example')]))
 def test_bad_dates(self):
  for x in ('2026-02-30','20261214',1):
   with self.subTest(x=x),self.assertRaises(ValueError):govern(dict(D,as_of=x))
 def test_determinism(self):self.assertEqual(govern(D),govern(dict(D,credentials=D['credentials'][::-1],identities=D['identities'][::-1])))
 def test_scale(self):self.assertEqual(govern(dict(D,credentials=[dict(D['credentials'][0],credential=str(i)) for i in range(5000)]))['tracked_active_per_identity']['billing-job'],5000)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'workloadrenewal.py','example.json'])),govern(D))
if __name__=='__main__':unittest.main()
