import json,sys,subprocess,unittest
from pathlib import Path
from peripheralroster import report
D=json.loads(Path('example.json').read_text());O=D['observations']
class T(unittest.TestCase):
 def test_summary(self):self.assertEqual(report(D)['counts'],{'allow':1,'deny':1,'review':1})
 def test_serial_absent(self):self.assertEqual(report(D)['observations'][-1]['reason'],'serial_not_observed')
 def test_class_deny(self):
  rules=[dict(D['rules'][0],decision='deny'),dict(D['rules'][1],decision='allow')]
  self.assertEqual(report(dict(D,rules=rules))['observations'][1]['decision'],'deny')
 def test_zone(self):self.assertEqual(report(dict(D,observations=[dict(O[0],zone='lab')]))['counts'],{'review':1})
 def test_no_serial_output(self):self.assertNotIn('retired-id',json.dumps(report(D)))
 def test_dupe(self):
  with self.assertRaises(ValueError):report(dict(D,observations=O*2))
 def test_bad_hex(self):
  with self.assertRaises(ValueError):report(dict(D,observations=[dict(O[0],vid='zzzz')]))
 def test_scale(self):self.assertEqual(report(dict(D,observations=[dict(O[0],record=str(i)) for i in range(5000)]))['counts'],{'allow':5000})
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'peripheralroster.py','example.json'])),report(D))
if __name__=='__main__':unittest.main()
