import json,sys,subprocess,unittest
from pathlib import Path
from modelconsent import gate
D=json.loads(Path('example.json').read_text());M=D['releases'][0]
def row(d=D):return gate(d)['models'][0]
def reviews():
 return [dict(model='mn',version='1.0',role=r,manifest_sha256=row()['manifest_sha256'],decision='approved',expires=D['as_of']) for r in ('data_rights','evaluation','release_owner')]
class T(unittest.TestCase):
 def test_bootstrap(self):self.assertEqual(len(row()['blocks']),3)
 def test_current(self):self.assertEqual(row(dict(D,reviews=reviews()))['outcome'],'all_reviews_current')
 def test_sort_use(self):self.assertEqual(row(),row(dict(D,releases=[dict(M,uses=M['uses'][::-1])])))
 def test_weight_change(self):self.assertEqual(set(row(dict(D,reviews=reviews(),releases=[dict(M,weights_sha256='d'*64)]))['blocks'].values()),{'manifest_changed'})
 def test_expiry(self):self.assertEqual(row(dict(D,reviews=[dict(reviews()[0],expires='2026-12-13')]))['blocks']['data_rights'],'expired')
 def test_hold(self):self.assertEqual(row(dict(D,reviews=[dict(reviews()[0],decision='hold')]))['blocks']['data_rights'],'hold')
 def test_duplicate(self):
  with self.assertRaises(ValueError):gate(dict(D,reviews=reviews()*2))
 def test_data_change(self):self.assertNotEqual(row()['manifest_sha256'],row(dict(D,releases=[dict(M,data_receipt_sha256='f'*64)]))['manifest_sha256'])
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'modelconsent.py','example.json'])),gate(D))
if __name__=='__main__':unittest.main()
