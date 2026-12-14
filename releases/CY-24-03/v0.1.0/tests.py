import json,sys,subprocess,unittest
from pathlib import Path
from custodyhandoff import custody
D=json.loads(Path('example.json').read_text());H=D['handoffs']
class T(unittest.TestCase):
 def test_current(self):self.assertEqual(custody(D)['current']['wallet-record']['custodian'],'team-b')
 def test_witness(self):self.assertEqual(custody(D)['handoffs'][-1]['issues'],['witnesses_not_independent'])
 def test_origin(self):self.assertIn('origin_not_current_custodian',custody(dict(D,handoffs=[H[-1]]))['handoffs'][0]['issues'])
 def test_chronology(self):self.assertIn('handoff_does_not_follow_current_record',custody(dict(D,handoffs=[dict(H[0],time=D['opening'][0]['time'])]))['handoffs'][0]['issues'])
 def test_duplicate(self):
  with self.assertRaises(ValueError):custody(dict(D,handoffs=H+H))
 def test_tie(self):
  with self.assertRaises(ValueError):custody(dict(D,handoffs=[H[0],dict(H[1],time=H[0]['time'])]))
 def test_input_order(self):self.assertEqual(custody(D),custody(dict(D,handoffs=H[::-1])))
 def test_no_secret_fields(self):
  with self.assertRaises(ValueError):custody(dict(D,handoffs=[dict(H[0],key_material='fictional')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'custodyhandoff.py','example.json'])),custody(D))
if __name__=='__main__':unittest.main()
