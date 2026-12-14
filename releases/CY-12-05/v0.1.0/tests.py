import json,sys,subprocess,unittest
from pathlib import Path
from queuebridge import bridge
D=json.loads(Path('example.json').read_text())
def observed(d=D):return bridge(d)['review_queue']
class T(unittest.TestCase):
 def test_integrated_sources(self):self.assertEqual({x['source'] for x in observed()},{'dispatch','renewal'})
 def test_priorities(self):self.assertEqual([x['priority'] for x in observed()],[0,0,1])
 def test_create(self):self.assertTrue(all(x['proposal']=='create' for x in observed()))
 def test_reopen(self):
  a=observed()[0];items=observed(dict(D,known=[dict(key=a['key'],ticket='existing',state='closed')]))
  self.assertEqual(items[0]['proposal'],'review_reopen')
 def test_open(self):
  a=observed()[0];items=observed(dict(D,known=[dict(key=a['key'],ticket='existing',state='open')]))
  self.assertEqual(items[0]['proposal'],'refresh_open')
 def test_missing_open_not_closed(self):self.assertEqual(bridge(D)['missing_open_review'],['prior-case'])
 def test_stable_owner_changes(self):
  work=D['dispatch']['work'][0];qs=observed(dict(D,dispatch={'work':[dict(work,owner='replacement')]}))
  self.assertEqual({x['key'] for x in qs},{x['key'] for x in observed()})
 def test_dupe(self):
  with self.assertRaises(ValueError):bridge(dict(D,renewal={'tasks':D['renewal']['tasks']*2}))
 def test_cli(self):self.assertEqual(json.loads(subprocess.check_output([sys.executable,'queuebridge.py','example.json'])),bridge(D))
if __name__=='__main__':unittest.main()
