import json,subprocess,sys,unittest
from pathlib import Path
from vendorcallback import audit
D=json.loads(Path('example.json').read_text());R=D['requests'][0]
class T(unittest.TestCase):
 def outcomes(self,**kw):return audit(dict(D,requests=[dict(R,**kw)]))
 def test_example(self):self.assertEqual(self.outcomes()['requests']['r'],['unregistered_reply','destination_changed','reply_differs'])
 def test_exact(self):self.assertEqual(self.outcomes(reply='VENDOR.EXAMPLE',destination='tokenOriginal')['review_count'],0)
 def test_subdomain(self):self.assertIn('unregistered_sender',self.outcomes(sender='sub.vendor.example')['requests']['r'])
 def test_unknown(self):self.assertIn('unknown_vendor',self.outcomes(vendor='new')['requests']['r'])
 def test_no_tokens(self):
  for k in ('tokenOriginal','tokenNew'):self.assertNotIn(k,json.dumps(self.outcomes()))
 def test_duplicate(self):
  with self.assertRaises(ValueError):audit(dict(D,requests=[R,R]))
 def test_bad_domains(self):
  for k in ('vendor.example.','-bad.example','x'):
   with self.subTest(k=k),self.assertRaises(ValueError):self.outcomes(reply=k)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'vendorcallback.py','example.json'])),audit(D))
 def test_scale(self):self.assertEqual(audit(dict(D,requests=[dict(R,request=str(i)) for i in range(5000)]))['review_count'],5000)
if __name__=='__main__':unittest.main()
