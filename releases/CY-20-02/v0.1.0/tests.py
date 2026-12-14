import copy,json,sys,subprocess,unittest
from pathlib import Path
from boundarycanvas import design,dot
D=json.loads(Path('example.json').read_text());X=D['flows'][0]
class T(unittest.TestCase):
 def test_crossing(self):self.assertEqual(design(D)[2][0]['review'],['boundary_approval_missing','restricted_transfer_to_external','service_owner_missing'])
 def test_internal(self):self.assertEqual(design(D)[2][1]['review'],[])
 def test_approval_does_not_remove_class_flag(self):
  x=dict(D,flows=[dict(X,approval='decision1')]);self.assertIn('restricted_transfer_to_external',design(x)[2][0]['review'])
 def test_reorder(self):self.assertEqual(dot(*design(D)),dot(*design(dict(D,services=D['services'][::-1],flows=D['flows'][::-1]))))
 def test_dot_labels_safe(self):
  d=copy.deepcopy(D);d['services'][0]['id']='bad";url='
  with self.assertRaises(ValueError):design(d)
 def test_duplicate(self):
  with self.assertRaises(ValueError):design(dict(D,flows=[X,dict(X,id='also')]))
 def test_unknown(self):
  with self.assertRaises(ValueError):design(dict(D,flows=[dict(X,target='missing')]))
 def test_no_original_approvals_in_dot(self):self.assertNotIn('publish',dot(*design(D)))
 def test_cli(self):
  out=subprocess.check_output([sys.executable,'boundarycanvas.py','example.json','--format','dot']).decode()
  self.assertEqual(out,dot(*design(D)));self.assertIn('color=red',out)
if __name__=='__main__':unittest.main()
