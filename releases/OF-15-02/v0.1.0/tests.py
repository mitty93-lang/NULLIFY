import copy,json,sys,unittest,subprocess,tempfile
from pathlib import Path
from preservechain import prepare,reconcile
D=json.loads(Path('example.json').read_text())
def pin(d=D):return {k:v for k,v in reconcile(d).items() if k!='matches_checkpoint'}
class T(unittest.TestCase):
 def test_exact(self):self.assertTrue(reconcile(D,pin())['matches_checkpoint'])
 def test_count(self):self.assertEqual(reconcile(D)['count'],3)
 def test_extension(self):
  p=pin(dict(D,events=D['events'][:2]))
  self.assertTrue(reconcile(D,p,True)['matches_checkpoint']);self.assertFalse(reconcile(D,p)['matches_checkpoint'])
 def test_truncation(self):self.assertFalse(reconcile(dict(D,events=D['events'][:2]),pin(),True)['matches_checkpoint'])
 def test_modified_events(self):
  x=copy.deepcopy(D);x['events'][2]['id']='different';self.assertFalse(reconcile(x,pin())['matches_checkpoint'])
 def test_content_change(self):
  x=copy.deepcopy(D);x['events'][1]['content_sha256']='b'*64
  with self.assertRaises(ValueError):prepare(x)
 def test_wrong_holder(self):
  x=copy.deepcopy(D);x['events'][1]['holder_from']='different'
  with self.assertRaises(ValueError):prepare(x)
 def test_reorder(self):
  with self.assertRaises(ValueError):prepare(dict(D,events=D['events'][::-1]))
 def test_cli(self):
  p=Path('example.json');o=json.loads(subprocess.check_output([sys.executable,'preservechain.py',str(p)]));self.assertEqual(o,pin())
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'checkpoint.json';f.write_text(json.dumps(o))
   self.assertTrue(json.loads(subprocess.check_output([sys.executable,'preservechain.py',str(p),'--check',str(f)]))['matches_checkpoint'])
if __name__=='__main__':unittest.main()
