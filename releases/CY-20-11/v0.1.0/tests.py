import unittest,itertools,random,json,subprocess,sys
from seatweave import schedule
from pathlib import Path
D=json.loads(Path('example.json').read_text())
class Cases(unittest.TestCase):
 def test_reassign(self): self.assertEqual(schedule(D)['assignments'],{'general':'beta','specific':'alpha'})
 def test_cli(self):
  r=subprocess.run([sys.executable,'seatweave.py','example.json'],capture_output=True)
  self.assertEqual(r.returncode,0)
  self.assertEqual(json.loads(r.stdout),schedule(D))
 def test_limits(self):
  for seats in (-1,True,5001):
   with self.subTest(seats=seats), self.assertRaises(ValueError): schedule({'sessions':[{'id':'x','seats':seats}],'people':[]})
 def test_empty(self): self.assertEqual(schedule({'sessions':[],'people':[]})['assignments'],{})
 def test_no_availability(self): self.assertEqual(schedule({'sessions':[],'people':[{'id':'a','available':[]}]})['unscheduled'],{'a':'no_availability'})
 def test_full(self):
  d={'sessions':[{'id':'x','seats':1}],'people':[{'id':i,'available':['x']} for i in 'ab']}
  self.assertEqual(schedule(d)['unscheduled'],{'b':'capacity'})
 def test_unknown(self):
  with self.assertRaises(ValueError): schedule({'sessions':[],'people':[{'id':'a','available':['x']}]})
 def test_duplicate(self):
  with self.assertRaises(ValueError): schedule({'sessions':[],'people':[{'id':'a','available':[]}]*2})
 def test_order(self): self.assertEqual(schedule({k:list(reversed(v)) for k,v in D.items()}),schedule(D))
 def test_scale(self):
  self.assertEqual(len(schedule({'sessions':[{'id':'x','seats':1000}],'people':[{'id':str(i),'available':['x']} for i in range(1000)]})['assignments']),1000)
 def test_optimal(self):
  rng=random.Random(1)
  for _ in range(70):
   caps={s:rng.randrange(3) for s in 'xyz'}
   av=[[s for s in caps if rng.random()<.5] for i in range(5)]
   best=max(sum(t is not None for t in z) for z in itertools.product(*[[None]+x for x in av]) if all(z.count(s)<=caps[s] for s in caps))
   d={'sessions':[{'id':s,'seats':v} for s,v in caps.items()],'people':[{'id':str(i),'available':x} for i,x in enumerate(av)]}
   self.assertEqual(len(schedule(d)['assignments']),best)
if __name__=='__main__': unittest.main()
