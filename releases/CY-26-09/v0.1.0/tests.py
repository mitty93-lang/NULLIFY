import copy,json,sys,subprocess,unittest
from pathlib import Path
from controlcatalog import compile_matrix,as_csv
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual(compile_matrix(D)['counts'],{'no_receipt':1,'pass':1})
 def test_unmapped(self):self.assertEqual(compile_matrix(D)['flows_without_controls'],['f2'])
 def test_design_not_overwritten(self):self.assertEqual(compile_matrix(D)['flows_with_design_review'],['f1'])
 def test_wrong_scope(self):
  x=copy.deepcopy(D);x['evidence'][0]['flow']='f2'
  with self.assertRaises(ValueError):compile_matrix(x)
 def test_stale_report(self):
  x=copy.deepcopy(D);x['design']['counts']={}
  with self.assertRaises(ValueError):compile_matrix(x)
 def test_boundary_only(self):
  x=copy.deepcopy(D);x['design']['flows'][1]['class']='restricted'
  self.assertEqual([r['control'] for r in compile_matrix(x)['matrix'] if r['flow']=='f2'],['control-b'])
 def test_formula_prefix(self):
  x=copy.deepcopy(D);x['controls'][0]['owner']='-external'
  self.assertIn(b"'-external",as_csv(compile_matrix(x)))
 def test_cli_json(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'controlcatalog.py','example.json'])),compile_matrix(D))
 def test_cli_csv(self):self.assertEqual(subprocess.check_output([sys.executable,'controlcatalog.py','example.json','--format','csv']),as_csv(compile_matrix(D)))
if __name__=='__main__':unittest.main()
