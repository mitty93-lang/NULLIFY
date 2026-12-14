import unittest,json,subprocess,sys
from pathlib import Path
from accountsteps import audit,STAGES
D=json.loads(Path('example.json').read_text())
class Tests(unittest.TestCase):
 def test_duration(self): self.assertEqual(audit(D)['cases'][0]['access_restoration_seconds'],1800)
 def test_next(self): self.assertEqual(audit(D)['cases'][0]['next_stage'],'sessions_reviewed')
 def test_premature(self): self.assertEqual(audit(D)['cases'][0]['unaccepted'][0]['reason'],'out_of_order')
 def test_cli(self): self.assertEqual(json.loads(subprocess.check_output([sys.executable,'accountsteps.py','example.json'])),audit(D))
 def test_close(self):
  d=[dict(case='x',time=f'2026-12-14T01:0{i}:00Z',stage=s) for i,s in enumerate(STAGES)]
  self.assertEqual(audit(d)['open_cases'],0)
 def test_duplicate(self): self.assertEqual(audit(D+[dict(D[0],time='2026-12-14T01:03:00Z')])['cases'][0]['unaccepted'][0]['reason'],'duplicate_stage')
 def test_tie(self):
  with self.assertRaises(ValueError): audit(D+[dict(D[1],time='2026-12-14T01:30:00Z')])
 def test_timezone_needed(self):
  with self.assertRaises(ValueError): audit([dict(D[0],time='2026-12-14T01:00:00')])
 def test_no_personal_fields(self):
  with self.assertRaises(ValueError): audit([dict(D[0],email='private')])
 def test_repeatable(self): self.assertEqual(audit(list(reversed(D))),audit(D))
 def test_scale(self):
  self.assertEqual(audit([dict(D[0],case=str(i)) for i in range(4000)])['open_cases'],4000)
if __name__=='__main__': unittest.main()
