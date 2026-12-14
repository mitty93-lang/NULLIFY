import copy,json,unittest,sys,subprocess
from pathlib import Path
from interopcompare import compare
C=json.loads(Path('example-contract.json').read_text());L=Path('example.csv').read_text();R=json.loads(Path('example-export.json').read_text())
class T(unittest.TestCase):
 def test_equivalent_types(self):self.assertEqual(compare(C,L,R)['matched_records'],1)
 def test_name_only(self):self.assertEqual(compare(C,L,[dict(R[0],amount='3.4')])['different'],[{'key':'first','different_fields':['amount']}])
 def test_missing(self):self.assertEqual(compare(C,L,[])['only_csv'],['first'])
 def test_extra(self):self.assertEqual(compare(C,L,R+[dict(R[0],id='second')])['only_json'],['second'])
 def test_duplicate(self):
  with self.assertRaises(ValueError):compare(C,L,R+R)
 def test_ragged(self):
  with self.assertRaises(ValueError):compare(C,L+'bad,1\n',R)
 def test_nullable(self):
  c=copy.deepcopy(C);c['fields'][-1]['nullable']=True
  self.assertTrue(compare(c,L.replace('1.200',''),[dict(R[0],amount=None)])['conforms'])
 def test_no_float_approximation(self):self.assertFalse(compare(C,L,[dict(R[0],amount='1.200000000000000000000000000001')])['conforms'])
 def test_cli(self):
  o=subprocess.check_output([sys.executable,'interopcompare.py','example-contract.json','example.csv','example-export.json'])
  self.assertEqual(json.loads(o),compare(C,L,R))
if __name__=='__main__':unittest.main()
