import copy,json,sys,subprocess,unittest
from pathlib import Path
from evidenceport import adapt,table
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_counts(self):self.assertEqual([x['source'] for x in adapt(D)['reports']],['feedgrid','volumecover','trainingreceipt'])
 def test_no_identifier_leak(self):self.assertNotIn('private',json.dumps(adapt(D)))
 def test_volume_mismatch(self):
  d=copy.deepcopy(D);d['reports'][1]['report']['volumes_checked']=0
  with self.assertRaises(ValueError):adapt(d)
 def test_training_mismatch(self):
  d=copy.deepcopy(D);d['reports'][2]['report']['counts']['overdue']=0
  with self.assertRaises(ValueError):adapt(d)
 def test_missing_hours(self):self.assertEqual(adapt(D)['reports'][0]['metrics']['missing_hours'],1)
 def test_unknown(self):
  d=copy.deepcopy(D);d['reports'][1]['source']='missing'
  with self.assertRaises(ValueError):adapt(d)
 def test_duplicate(self):
  with self.assertRaises(ValueError):adapt(dict(D,reports=D['reports']*2))
 def test_csv_labels(self):
  d=copy.deepcopy(D);d['reports'][0]['report_key']='-safe'
  self.assertIn(b"'-safe,feedgrid",table(adapt(d)))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'evidenceport.py','example.json'])),adapt(D))
 def test_csv_cli(self):self.assertEqual(subprocess.check_output([sys.executable,'evidenceport.py','example.json','--format','csv']),table(adapt(D)))
if __name__=='__main__':unittest.main()
