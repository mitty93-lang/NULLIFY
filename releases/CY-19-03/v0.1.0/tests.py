import json,subprocess,sys,unittest
from pathlib import Path
from dutybridge import handoff
D=json.loads(Path('example.json').read_text());R=D['coverage'][0]
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(handoff(D)['counts'],{'handoff_overdue':1,'no_current_coverage':1,'team_changed_since_acceptance':1})
 def test_ranking(self):self.assertEqual(handoff(D)['handoffs'][0]['case'],'b')
 def test_boundary(self):self.assertEqual(handoff(dict(D,as_of='2026-12-14T03:30:00Z'))['counts']['awaiting_acceptance'],1)
 def test_overlap(self):self.assertEqual(handoff(dict(D,coverage=[R,dict(R,id='also',team='shift-b')]))['counts']['overlapping_coverage'],2)
 def test_exclusive_end(self):self.assertEqual(handoff(dict(D,as_of=R['end']))['counts']['no_current_coverage'],3)
 def test_late_accept(self):self.assertEqual(handoff(dict(D,receipts=[dict(case='a',team='shift-a',accepted='2026-12-14T03:31:00Z')]))['counts']['accepted_late'],1)
 def test_future_receipt(self):
  with self.assertRaises(ValueError):handoff(dict(D,receipts=[dict(case='a',team='shift-a',accepted='2026-12-14T05:31:00Z')]))
 def test_duplicate_case(self):
  with self.assertRaises(ValueError):handoff(dict(D,cases={'cases':D['cases']['cases']*2}))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'dutybridge.py','example.json'])),handoff(D))
if __name__=='__main__':unittest.main()
