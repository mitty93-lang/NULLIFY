import json,subprocess,sys,unittest
from pathlib import Path
from fieldcurtain import scrub
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_array(self):self.assertEqual(scrub(D)['record']['r'],[{'keep':1},{}])
 def test_input(self):self.assertIn('x',D['record']['r'][0])
 def test_counts(self):self.assertEqual(scrub(D)['removals'],{'r.*.x':2})
 def test_unmatched(self):self.assertEqual(scrub(dict(D,rules=['missing']))['unmatched_rules'],['missing'])
 def test_wildcard(self):
  with self.assertRaises(ValueError):scrub(dict(D,rules=['r.*']))
 def test_dupe(self):
  with self.assertRaises(ValueError):scrub(dict(D,rules=D['rules']*2))
 def test_null(self):self.assertEqual(scrub({'record':{'x':None},'rules':['x']})['removals'],{'x':1})
 def test_array_only(self):self.assertEqual(scrub({'record':{'r':{'i':{'x':1}}},'rules':['r.*.x']})['removals'],{'r.*.x':0})
 def test_scale(self):self.assertEqual(scrub({'record':{'r':[{'x':1} for _ in range(10000)]},'rules':['r.*.x']})['removals'],{'r.*.x':10000})
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'fieldcurtain.py','example.json','--require-match'])),scrub(D))
 def test_errors(self):
  r=subprocess.run([sys.executable,'fieldcurtain.py','absent.json'],capture_output=True);self.assertEqual((r.returncode,r.stdout),(2,b''))
if __name__=='__main__':unittest.main()
