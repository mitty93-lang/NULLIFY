import unittest,subprocess,json,sys
from pathlib import Path
from restartwaves import plan
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_waves(self): self.assertEqual(plan(D,2)['waves'],[['identity'],['files'],['billing']])
 def test_blocked(self): self.assertEqual(plan(D,2)['blocked']['audit']['blocked_dependencies'],['archive'])
 def test_cleared(self): self.assertTrue(plan(D,2)['blocked']['archive']['own_clearance_missing'])
 def test_capacity(self):
  d=[dict(D[0],service=x,priority=p) for x,p in [('one',2),('two',1),('three',1)]]
  self.assertEqual(plan(d,2)['waves'],[['three','two'],['one']])
 def test_cycle(self):
  with self.assertRaises(ValueError): plan([dict(D[0],requires=['files']),D[1]],2)
 def test_unknown(self):
  with self.assertRaises(ValueError): plan([D[1]],2)
 def test_dup(self):
  with self.assertRaises(ValueError): plan([D[0],D[0]],2)
 def test_strict(self):
  with self.assertRaises(ValueError): plan([dict(D[0],cleared='yes')],2)
 def test_permutation(self): self.assertEqual(plan(D,2),plan(D[::-1],2))
 def test_cli(self): self.assertEqual(json.loads(subprocess.check_output([sys.executable,'restartwaves.py','example.json','--lanes','2'])),plan(D,2))
 def test_deep(self):
  d=[dict(D[0],service=str(i),requires=[str(i-1)] if i else []) for i in range(3000)]
  self.assertEqual(len(plan(d,100)['waves']),3000)
if __name__=='__main__': unittest.main()
