import json,sys,unittest,subprocess,copy
from pathlib import Path
from hardeningdelta import diff
D=json.loads(Path('example.json').read_text())
def changes():return {r['resource']:r for r in diff(D)['changes']}
class T(unittest.TestCase):
 def test_resolution(self):self.assertEqual(changes()['cloud/db']['cleared_findings'],['not_encrypted'])
 def test_regression(self):self.assertEqual(changes()['cloud/db']['new_findings'],['backup_stale'])
 def test_absence_not_resolution(self):self.assertEqual((changes()['cloud/archive']['state'],changes()['cloud/archive']['cleared_findings']),('not_observed',[]))
 def test_new(self):self.assertEqual(changes()['cloud/new']['state'],'newly_observed')
 def test_dns(self):self.assertEqual(changes()['dev']['new_findings'],['transport_unknown','unapproved_resolver:192.0.2.70'])
 def test_order(self):
  d=copy.deepcopy(D);d['baseline']['volume']['volumes'].reverse();self.assertEqual(diff(D),diff(d))
 def test_same_time(self):
  with self.assertRaises(ValueError):diff(dict(D,current=D['baseline']))
 def test_inconsistent(self):
  d=copy.deepcopy(D);d['current']['resolver']['devices']['dev']['review']=False
  with self.assertRaises(ValueError):diff(d)
 def test_bad_ip(self):
  d=copy.deepcopy(D);d['current']['resolver']['devices']['dev']['unapproved']=['domain.example']
  with self.assertRaises(ValueError):diff(d)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'hardeningdelta.py','example.json'])),diff(D))
if __name__=='__main__':unittest.main()
