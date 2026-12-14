import json,sys,subprocess,unittest
from pathlib import Path
from transitwindow import compare
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_status(self):self.assertEqual(compare(D)['counts'],{'multiple_candidates':1,'unique_candidate':1,'unmatched':1})
 def test_offset(self):self.assertEqual(compare(D)['mail_review'][0]['offset_seconds'],60)
 def test_trace_is_required(self):self.assertEqual(compare(D)['mail_review'][-1]['candidate_count'],0)
 def test_reused(self):
  m=D['mail']+[dict(D['mail'][0],record='mail-d')]
  self.assertEqual(compare(dict(D,mail=m))['counts']['network_record_reused'],2)
 def test_outside_window(self):self.assertEqual(compare(dict(D,tolerance_seconds=59))['counts']['unmatched'],2)
 def test_digest_validation(self):
  with self.assertRaises(ValueError):compare(dict(D,mail=[dict(D['mail'][0],evidence_sha256='x')]))
 def test_dup(self):
  with self.assertRaises(ValueError):compare(dict(D,network=D['network']*2))
 def test_order(self):self.assertEqual(compare(D),compare(dict(D,network=D['network'][::-1],mail=D['mail'][::-1])))
 def test_scale(self):
  m=[dict(D['mail'][0],record=str(i)) for i in range(4000)]
  self.assertEqual(compare(dict(D,mail=m))['counts']['network_record_reused'],4000)
 def test_ambiguous_can_overlap_unique(self):
  d=dict(D,mail=D['mail']+[dict(D['mail'][1],record='extra',time='2026-12-14T01:59:20Z')])
  self.assertEqual(compare(d)['counts']['network_record_reused'],1)
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'transitwindow.py','example.json'])),compare(D))
if __name__=='__main__':unittest.main()
