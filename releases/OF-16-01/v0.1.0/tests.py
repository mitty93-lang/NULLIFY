import copy,json,sys,subprocess,unittest
from pathlib import Path
from evidencecalendar import schedule,calendar
D=json.loads(Path('example.json').read_text());A=D['controls'][0]
class T(unittest.TestCase):
 def test_dates(self):self.assertEqual([(r['due'],r['state']) for r in schedule(D)['tasks']],[('2026-12-05','overdue'),('2026-12-14','today')])
 def test_vtodo(self):
  b=calendar(schedule(D));self.assertEqual(b.count(b'BEGIN:VTODO\r\n'),2);self.assertIn(b'DUE;VALUE=DATE:20261205',b)
 def test_no_actions(self):
  b=calendar(schedule(D))
  for k in (b'ATTENDEE',b'ORGANIZER',b'VALARM',b'RRULE'):self.assertNotIn(k,b)
 def test_fold(self):
  r=schedule(dict(D,controls=[dict(A,owner='a'*80)]));b=calendar(r)
  self.assertTrue(all(len(line)<=75 for line in b.split(b'\r\n')))
  self.assertNotIn(b'\n',b.replace(b'\r\n',b''))
  self.assertIn(b'a'*80,b.replace(b'\r\n ',b''))
 def test_uid_stable(self):
  x=copy.deepcopy(D);x['as_of']='2026-12-15'
  self.assertEqual(schedule(D)['tasks'][0]['uid'],schedule(x)['tasks'][0]['uid'])
 def test_uid_namespace(self):
  self.assertNotEqual(schedule(D)['tasks'][0]['uid'],schedule(dict(D,calendar_id='other'))['tasks'][0]['uid'])
 def test_injection(self):
  with self.assertRaises(ValueError):schedule(dict(D,controls=[dict(A,owner='test\nATTENDEE:wrong')]))
 def test_future_review(self):
  with self.assertRaises(ValueError):schedule(dict(D,controls=[dict(A,last_review='2026-12-20')]))
 def test_cli(self):
  out=subprocess.check_output([sys.executable,'evidencecalendar.py','example.json','--format','ics'])
  self.assertEqual(out,calendar(schedule(D)))
if __name__=='__main__':unittest.main()
