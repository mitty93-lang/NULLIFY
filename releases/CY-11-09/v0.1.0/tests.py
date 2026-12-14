import json,sys,subprocess,unittest
from pathlib import Path
from rightstrim import shrink
D=json.loads(Path('example.json').read_text());A=D['sharing'][0]
def row(out,id):return next(x for x in out['shares'] if x['record']==id)
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(shrink(D)['counts'],{'already_expired':1,'narrow_direct':1,'remove_direct':1,'review_inheritance':1})
 def test_never_grants(self):self.assertEqual(row(shrink(D),'r1')['candidate_rights'],['view'])
 def test_no_extension(self):
  x=shrink(dict(D,sharing=[dict(A,expires='2026-12-15')]))
  self.assertEqual(row(x,'r1')['candidate_expiry'],'2026-12-15')
 def test_inherited_not_remove(self):self.assertEqual((row(shrink(D),'r2')['candidate_rights'],row(shrink(D),'r2')['inherits_from']),(None,'folder'))
 def test_fully_compatible(self):self.assertEqual(row(shrink(dict(D,sharing=[dict(A,rights=['view'],expires='2026-12-20')])),'r1')['proposal'],'no_change')
 def test_no_intersection(self):self.assertEqual(row(shrink(dict(D,sharing=[dict(A,rights=['edit'])])),'r1')['proposal'],'remove_direct')
 def test_duplicate(self):
  with self.assertRaises(ValueError):shrink(dict(D,sharing=[A,A]))
 def test_bad_right(self):
  with self.assertRaises(ValueError):shrink(dict(D,sharing=[dict(A,rights=['*'])]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'rightstrim.py','example.json'])),shrink(D))
 def test_scale(self):self.assertEqual(shrink(dict(D,sharing=[dict(A,record=str(i)) for i in range(5000)]))['counts'],{'narrow_direct':5000})
if __name__=='__main__':unittest.main()
