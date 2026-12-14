import copy,json,subprocess,sys,unittest
from pathlib import Path
from federationready import readiness
D=json.loads(Path('example.json').read_text());C=D['checks'][0]
def row(x=D):return readiness(x)['applications'][0]
class T(unittest.TestCase):
 def test_summary(self):self.assertEqual(readiness(D)['counts'],{'needs_review':1,'qualified_record':1})
 def test_old_revision(self):self.assertEqual(next(x for x in row()['evidence'] if x['cohort']=='service-desk')['status'],'no_current_revision_evidence')
 def test_stale(self):self.assertEqual(row()['evidence'][0]['status'],'stale')
 def test_revision_receipt(self):self.assertEqual(row()['evidence'][-1]['receipt'],'r1')
 def test_failed_latest(self):
  d=copy.deepcopy(D);d['checks'][0]['observed']='2026-12-13';d['checks'].append(dict(C,receipt='failed',result='failed'))
  self.assertEqual(row(d)['evidence'][-1]['status'],'failed')
 def test_dupe_date(self):
  with self.assertRaises(ValueError):row(dict(D,checks=D['checks']+[dict(C,receipt='other')]))
 def test_future(self):
  with self.assertRaises(ValueError):row(dict(D,checks=[dict(C,observed='2026-12-15')]))
 def test_unplanned(self):
  with self.assertRaises(ValueError):row(dict(D,checks=[dict(C,cohort='unknown')]))
 def test_duplicate_older_dates(self):
  x=dict(C,observed='2026-12-12',receipt='older1')
  with self.assertRaises(ValueError):row(dict(D,checks=D['checks']+[x,dict(x,receipt='older2')]))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'federationready.py','example.json'])),readiness(D))
if __name__=='__main__':unittest.main()
