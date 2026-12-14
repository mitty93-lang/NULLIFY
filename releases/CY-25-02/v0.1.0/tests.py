import copy,json,unittest,subprocess,sys
from pathlib import Path
from boundaryexport import project
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_projection(self):self.assertEqual(project(D)['transfer_preview']['records'],[{'state':'ready','count':4},{'state':'held'}])
 def test_no_private_id(self):self.assertNotIn('private',json.dumps(project(D)))
 def test_optional(self):self.assertEqual(project(D)['receipt']['missing_optional_fields'],1)
 def test_required(self):
  x=copy.deepcopy(D);del x['records'][0]['values']['status']['state']
  with self.assertRaises(ValueError):project(x)
 def test_bool_not_count(self):
  x=copy.deepcopy(D);x['records'][0]['values']['status']['count']=True
  with self.assertRaises(ValueError):project(x)
 def test_reordered_policy(self):
  x=copy.deepcopy(D);x['policy']['fields'].reverse();x['policy']['fields'][-1]['choices'].reverse()
  self.assertEqual(project(D)['receipt'],project(x)['receipt'])
 def test_changes_digest(self):
  x=copy.deepcopy(D);x['records'][0]['values']['status']['count']=5
  self.assertNotEqual(project(D)['receipt']['preview_sha256'],project(x)['receipt']['preview_sha256'])
 def test_reject_free_text(self):
  x=copy.deepcopy(D);x['records'][0]['values']['status']['state']='This is not allowed'
  with self.assertRaises(ValueError):project(x)
 def test_duplicate_record(self):
  with self.assertRaises(ValueError):project(dict(D,records=D['records']*2))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'boundaryexport.py','example.json'])),project(D))
if __name__=='__main__':unittest.main()
