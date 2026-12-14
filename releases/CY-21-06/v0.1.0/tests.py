import json,sys,subprocess,unittest
from pathlib import Path
from drillhandoff import tabletop
D=json.loads(Path('example.json').read_text());A=D['actions']
class T(unittest.TestCase):
 def c(self,d=D):return tabletop(d)['results']['contact']
 def test_boundary(self):self.assertEqual(self.c()['outcome'],'met')
 def test_late(self):self.assertEqual(self.c(dict(D,actions=A[:-1]+[dict(A[-1],time='2026-12-14T03:10:01Z')]))['outcome'],'late')
 def test_role(self):self.assertEqual(self.c()['unaccepted'],[['wrong','wrong_role']])
 def test_unaccepted(self):self.assertEqual(self.c(dict(D,actions=[A[-1]]))['outcome'],'not_completed')
 def test_absent(self):self.assertEqual(tabletop(D)['results']['evidence']['outcome'],'not_completed')
 def test_reordered(self):self.assertEqual(tabletop(D),tabletop(dict(D,actions=A[::-1])))
 def test_duplicate(self):
  with self.assertRaises(ValueError):tabletop(dict(D,actions=A+A))
 def test_predate(self):
  with self.assertRaises(ValueError):tabletop(dict(D,actions=[dict(A[0],time='2026-12-14T02:55:00Z')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'drillhandoff.py','example.json'])),tabletop(D))
if __name__=='__main__':unittest.main()
