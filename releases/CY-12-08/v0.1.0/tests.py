import json,sys,subprocess,unittest
from pathlib import Path
from casefold import cases
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_trace(self):self.assertEqual([x['alert_ids'] for x in cases(D)['cases']],[['d'],['a','b'],['c']])
 def test_ownership(self):self.assertEqual(cases(D)['unowned_cases'],1)
 def test_never_chain(self):self.assertEqual(len(cases(D)['cases']),3)
 def test_permuted(self):self.assertEqual(cases(D),cases(dict(D,alerts=D['alerts'][::-1])))
 def test_dupe(self):
  with self.assertRaises(ValueError):cases(dict(D,alerts=D['alerts']*2))
 def test_no_raw(self):
  with self.assertRaises(ValueError):cases(dict(D,alerts=[dict(D['alerts'][0],raw_payload='junk')]))
 def test_bad_time(self):
  with self.assertRaises(ValueError):cases(dict(D,alerts=[dict(D['alerts'][0],time='2026-12-14T01:00:00')]))
 def test_scale(self):self.assertEqual(cases(dict(D,alerts=[dict(D['alerts'][0],id=str(i)) for i in range(10000)]))['alerts_reconciled'],10000)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'casefold.py','example.json'])),cases(D))
if __name__=='__main__':unittest.main()
