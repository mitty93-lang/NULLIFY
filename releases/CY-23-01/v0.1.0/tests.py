import json,sys,subprocess,unittest
from pathlib import Path
from updatetrail import review
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def result(self,d=D):return review(d)['devices']['phone']
 def test_stays(self):self.assertEqual(self.result()['reference_consistent_build'],'buildB')
 def test_failed(self):self.assertEqual(self.result()['download_failures'],1)
 def test_unexpected(self):self.assertEqual(self.result()['attempts'][-1]['review'],['transition_not_in_reference'])
 def test_rollback_reference(self):
  with self.assertRaises(ValueError):review(dict(D,releases=[dict(D['releases'][0],to_order=0)]))
 def test_reordered(self):self.assertEqual(review(D),review(dict(D,events=D['events'][::-1])))
 def test_duplicate(self):
  with self.assertRaises(ValueError):review(dict(D,events=D['events']*2))
 def test_tie(self):
  with self.assertRaises(ValueError):review(dict(D,events=[D['events'][0],dict(D['events'][1],time=D['events'][0]['time'])]))
 def test_install_failure(self):self.assertEqual(self.result(dict(D,events=[dict(D['events'][0],result='installation_failed')]))['installation_failures'],1)
 def test_lied_about_start(self):self.assertIn('start_disagrees_with_last_verified',self.result(dict(D,events=[D['events'][1]]))['attempts'][0]['review'])
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'updatetrail.py','example.json'])),review(D))
if __name__=='__main__':unittest.main()
