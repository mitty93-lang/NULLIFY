import copy,json,sys,unittest,subprocess
from pathlib import Path
from benchmarkfence import assess
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_clean(self):self.assertTrue(assess(D)['valid_for_declared_checks'])
 def test_group(self):
  x=copy.deepcopy(D);x['records'][2]['group']='g1';self.assertEqual(assess(x)['group_overlap_counts'],{'train__test':1})
 def test_fingerprint(self):
  x=copy.deepcopy(D);x['records'][2]['sha256']='a'*64;self.assertIn('cross_split_content',assess(x)['issues'])
 def test_source(self):
  x=copy.deepcopy(D);x['records'][2]['source']='site-a';self.assertIn('test_source_not_held_out',assess(x)['issues'])
  x['require_holdout_sources']=False;self.assertTrue(assess(x)['valid_for_declared_checks'])
 def test_missing_label(self):self.assertIn('test_label_shortfall',assess(dict(D,records=D['records'][:-1]))['issues'])
 def test_order(self):self.assertEqual(assess(D),assess(dict(D,records=D['records'][::-1])))
 def test_no_record_identifiers(self):self.assertNotIn('site-a',json.dumps(assess(D)))
 def test_dup(self):
  with self.assertRaises(ValueError):assess(dict(D,records=D['records']*2))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'benchmarkfence.py','example.json'])),assess(D))
 def test_scale(self):
  x=D['records']+[dict(D['records'][0],id=str(i)) for i in range(5000)];self.assertEqual(assess(dict(D,records=x))['split_counts']['train'],5002)
if __name__=='__main__':unittest.main()
