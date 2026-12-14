import copy,json,sys,subprocess,unittest
from pathlib import Path
from cleanroomreceipt import assess
D=json.loads(Path('example.json').read_text());A=D['records'][0]
def one(k,d=D):return next(x for x in assess(d)['services'] if x['service']==k)
class T(unittest.TestCase):
 def test_timing(self):self.assertEqual(one('identity')['status'],'verified_record')
 def test_overlap(self):self.assertEqual(one('files')['reasons'],['overlapped_earlier_wave','target_exceeded'])
 def test_held(self):self.assertEqual(one('archive')['reasons'],['held_in_plan'])
 def test_missing_prefix(self):self.assertIn('prior_wave_not_completely_verified',one('files',dict(D,records=[D['records'][1]]))['reasons'])
 def test_failure(self):
  x=copy.deepcopy(D);x['records'][0]['outcome']='failed';self.assertIn('restore_failed',one('identity',x)['reasons']);self.assertIn('prior_wave_not_completely_verified',one('files',x)['reasons'])
 def test_held_ran(self):self.assertEqual(one('archive',dict(D,records=[dict(A,service='archive')]))['reasons'],['held_service_ran'])
 def test_zero_time(self):
  with self.assertRaises(ValueError):assess(dict(D,records=[dict(A,finish=A['start'])]))
 def test_dupe(self):
  with self.assertRaises(ValueError):assess(dict(D,records=D['records']*2))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'cleanroomreceipt.py','example.json'])),assess(D))
if __name__=='__main__':unittest.main()
