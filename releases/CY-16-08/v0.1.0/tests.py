import hashlib,json,subprocess,sys,unittest
from pathlib import Path
from framepick import select
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_requested(self):self.assertEqual(len(select(D)['strata']['access']['selected']),1)
 def test_short(self):self.assertEqual(select(D)['strata']['change']['shortfall'],1)
 def test_empty(self):self.assertEqual(select(D)['strata']['backup']['shortfall'],1)
 def test_bad_seed(self):
  with self.assertRaises(ValueError):select(dict(D,seed=''))
 def test_duplicate(self):
  with self.assertRaises(ValueError):select(dict(D,items=D['items']*2))
 def test_unknown_stratum(self):
  with self.assertRaises(ValueError):select(dict(D,items=[{'id':'A','stratum':'unknown'}]))
 def test_input_order(self):self.assertEqual(select(D),select(dict(D,items=D['items'][::-1])))
 def test_frame_changes(self):self.assertNotEqual(select(D)['frame_sha256'],select(dict(D,items=D['items'][:-1]))['frame_sha256'])
 def test_independent_rank(self):
  expected=min(['A1','A2'],key=lambda s:hashlib.sha256(bytes([0]).join(x.encode() for x in ('FramePick-v1',D['seed'],'access',s))).digest())
  self.assertEqual(select(D)['strata']['access']['selected'],[expected])
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'framepick.py','example.json'])),select(D))
 def test_scale(self):self.assertEqual(select(dict(D,items=[{'id':str(i),'stratum':'access'} for i in range(10000)]))['strata']['access']['population'],10000)
if __name__=='__main__':unittest.main()
