import json,sys,subprocess,unittest,copy
from pathlib import Path
from statuspack import make,text_preview
D=json.loads(Path('example.json').read_text());A=D['records'][0]
class T(unittest.TestCase):
 def test_preview(self):self.assertEqual(make(D)['public_preview'][0]['service'],'Customer Portal')
 def test_private_fields(self):
  s=text_preview(make(D));self.assertNotIn('private',s);self.assertNotIn('internal',s);self.assertNotIn('withheld',s)
 def test_not_approved(self):self.assertEqual(make(D)['internal_holds'][0]['reason'],'latest_receipt_not_approved')
 def test_no_old_fallback(self):
  d=dict(D,records=[A,dict(A,receipt='another',observed='2026-12-14T05:30:00Z',approved_for_public=False)])
  self.assertEqual(make(d)['public_preview'],[])
 def test_update_due(self):
  r=make(dict(D,as_of='2026-12-14T06:00:00Z'))['public_preview'][0]
  self.assertTrue(r['update_due']);self.assertIsNone(r['next_update_utc'])
 def test_no_unsupported_restoration(self):
  with self.assertRaises(ValueError):make(dict(D,records=[dict(A,stage='resolved')]))
 def test_no_arbitrary_technical_fields(self):
  with self.assertRaises(ValueError):make(dict(D,records=[dict(A,details='not allowed')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'statuspack.py','example.json'])),make(D))
 def test_text_cli(self):self.assertEqual(subprocess.check_output([sys.executable,'statuspack.py','example.json','--format','text']).decode(),text_preview(make(D))+'\n')
if __name__=='__main__':unittest.main()
