import json,sys,unittest,subprocess
from pathlib import Path
from feedgrid import run
D=json.loads(Path('example.json').read_text())
class T(unittest.TestCase):
 def test_missing(self):self.assertEqual(run(D)['a']['missing'],['2026-12-14T01:00:00Z'])
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'feedgrid.py','example.json'])),run(D))
 def test_bad(self):
  for k,v in [('hours',True),('hours',745),('feeds',['a','a']),('received',D['received']*2),('received',[['z',D['start']]]),('start','2026-12-14')]:
   with self.subTest(k=k,v=v),self.assertRaises(ValueError):run(dict(D,**{k:v}))
 def test_no_receipts(self):self.assertEqual(len(run(dict(D,received=[]))['a']['missing']),2)
if __name__=='__main__':unittest.main()
