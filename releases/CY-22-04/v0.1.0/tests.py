import json,sys,unittest,subprocess
from pathlib import Path
from losspacket import assemble
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_split(self):self.assertEqual(assemble(D)['invoices'][0]['allocated_minor'],5000)
 def test_unallocated(self):self.assertEqual(assemble(D)['invoices'][1]['unallocated_minor'],1000)
 def test_evidence(self):self.assertEqual(assemble(D)['invoices'][0]['evidence'],'invoice-A')
 def test_currencies(self):self.assertEqual([r['currency'] for r in assemble(D)['totals']],['EUR','USD','USD'])
 def test_over(self):
  with self.assertRaises(ValueError):assemble(dict(D,allocations=[dict(D['allocations'][0],amount_minor=10001)]))
 def test_duplicate(self):
  with self.assertRaises(ValueError):assemble(dict(D,allocations=D['allocations']*2))
 def test_unknown(self):
  with self.assertRaises(ValueError):assemble(dict(D,allocations=[dict(D['allocations'][0],invoice='missing')]))
 def test_bad_minor(self):
  for z in (True,1.1,-1,0):
   with self.subTest(z=z),self.assertRaises(ValueError):assemble(dict(D,allocations=[dict(D['allocations'][0],amount_minor=z)]))
 def test_order(self):self.assertEqual(assemble(D),assemble(dict(D,allocations=D['allocations'][::-1])))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'losspacket.py','example.json'])),assemble(D))
if __name__=='__main__':unittest.main()
