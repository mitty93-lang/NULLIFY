import copy,json,sys,unittest,subprocess
from pathlib import Path
from recoverybrief import create
D=json.loads(Path('example.json').read_text())
def pick(out,key):return next(x for x in out['services'] if x['service']==key)
class T(unittest.TestCase):
 def test_currency(self):self.assertEqual(pick(create(D),'files')['allocated_minor_by_currency'],{'EUR':456,'USD':123})
 def test_held(self):self.assertEqual(pick(create(D),'archive')['review'],['held_service','no_coordination_reference'])
 def test_owner(self):self.assertEqual(pick(create(D),'identity')['review'],['no_coordination_owner'])
 def test_unassigned(self):self.assertEqual(create(D)['unassigned_invoice_ids'],['c'])
 def test_duplicate_amount_prevention(self):
  x=copy.deepcopy(D);x['coordination'][1]['invoice_ids']=['a']
  with self.assertRaises(ValueError):create(x)
 def test_scope(self):
  x=copy.deepcopy(D);x['coordination'][0]['service']='wrong'
  with self.assertRaises(ValueError):create(x)
 def test_bad_total(self):
  with self.assertRaises(ValueError):create(dict(D,restart=dict(D['restart'],planned_services=0)))
 def test_evidence(self):self.assertEqual(pick(create(D),'files')['evidence_refs'],['doc-a','doc-b'])
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'recoverybrief.py','example.json'])),create(D))
if __name__=='__main__':unittest.main()
