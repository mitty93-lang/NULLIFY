import json,unittest,sys,subprocess
from pathlib import Path
from runnerlane import route
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_totals(self):self.assertEqual(route(D)['totals'],{'unroutable':1,'unsafe_candidate':1,'ready':1})
 def test_one_safe_is_not_enough(self):self.assertEqual(route(D)['jobs']['pr-tests']['eligible_safe_candidates'],['dedicated'])
 def test_untrusted_reasons(self):self.assertEqual(len(route(D)['jobs']['pr-tests']['incompatible_candidates']['shared']),3)
 def test_disabled_runner(self):self.assertEqual(route(dict(D,runners=[D['runners'][0],dict(D['runners'][1],enabled=False)]))['jobs']['pr-tests']['state'],'ready')
 def test_all_labels_required(self):self.assertEqual(route(D)['jobs']['release']['eligible_safe_candidates'],['shared'])
 def test_untrusted_secret(self):self.assertIn('untrusted_job_requests_secrets',route(dict(D,jobs=[dict(D['jobs'][0],needs_secrets=True)]))['jobs']['pr-tests']['incompatible_candidates']['dedicated'])
 def test_bad(self):
  for x in ([],['linux','linux'],[None]):
   with self.subTest(x=x),self.assertRaises(ValueError):route(dict(D,jobs=[dict(D['jobs'][0],labels=x)]))
 def test_order(self):self.assertEqual(route(D),route(dict(D,runners=D['runners'][::-1],jobs=D['jobs'][::-1])))
 def test_scale(self):self.assertEqual(route(dict(D,jobs=[dict(D['jobs'][0],id=str(i)) for i in range(1000)]))['totals']['unsafe_candidate'],1000)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'runnerlane.py','example.json'])),route(D))
if __name__=='__main__':unittest.main()
