import copy,json,sys,subprocess,unittest
from pathlib import Path
from patchlink import match
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(match(D)['counts'],{'affected_version_observed':1,'evaluated':1,'inventory_version_unknown':1,'no_mapping':1,'withdrawn':1})
 def test_version_exact(self):self.assertNotIn('third',json.dumps(match(D)))
 def test_revision_mismatch(self):
  x=copy.deepcopy(D);x['mappings'][0]['revision']=1
  self.assertEqual(match(x)['rows'][0]['status'],'mapping_needs_current_revision')
 def test_withdrawal(self):self.assertEqual(match(D)['rows'][1]['deployments'],[])
 def test_ack_does_not_exempt(self):
  x=copy.deepcopy(D);x['bulletins']['notices'][0]['state']='acknowledged'
  self.assertEqual(match(x)['counts']['affected_version_observed'],1)
 def test_dup(self):
  with self.assertRaises(ValueError):match(dict(D,deployments=D['deployments']*2))
 def test_bad_ref(self):
  x=copy.deepcopy(D);x['mappings'][0]['notice']='missing'
  with self.assertRaises(ValueError):match(x)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'patchlink.py','example.json'])),match(D))
 def test_scale(self):
  rows=[dict(D['deployments'][0],deployment=str(i)) for i in range(5000)]
  self.assertEqual(match(dict(D,deployments=rows))['counts']['affected_version_observed'],5000)
if __name__=='__main__':unittest.main()
