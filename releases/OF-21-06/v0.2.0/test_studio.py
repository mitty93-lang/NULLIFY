import tempfile,unittest,sqlite3,zipfile,json
from pathlib import Path
from studio import Studio,ROOT,sha,enc,KINDS,parse,packed
class Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.d=Path(self.tmp.name);self.s=Studio(self.d/'x.sqlite');self.s.create()
    self.paths=[ROOT/'examples'/x for x in KINDS];self.pins=[sha(p.read_bytes()) for p in self.paths]
 def tearDown(self):self.tmp.cleanup()
 def add(self,expected=0,paths=None):
    p=paths or self.paths;return self.s.intake(expected,p,[sha(x.read_bytes()) for x in p],'2026-12-13')
 def test_complete_workflow(self):
    self.add();r=self.s.review(1,'2026-12-13');self.assertEqual(r['result']['participants'],2)
    self.assertEqual(r['result']['courses'][0]['actions'],{'update_version':1})
    self.assertEqual(r['result']['courses'][1]['actions'],{'current':1,'reassess':1})
    k=r['review_sha256'];a=self.d/'a.zip';b=self.d/'b.zip'
    with self.assertRaises(ValueError):self.s.export(k,a)
    self.s.approve(k);self.s.export(k,a);self.s.export(k,b);self.assertEqual(a.read_bytes(),b.read_bytes());self.assertTrue(self.s.verify(k,a)['verified'])
    with zipfile.ZipFile(a) as z:
      for n in z.namelist():self.assertNotIn(b'fictional-learner-',z.read(n))
    with self.assertRaises(FileExistsError):self.s.export(k,a)
    with self.assertRaises(ValueError):self.s.approve(k)
 def test_revision_and_stale_approval(self):
    self.add();r=self.s.review(1,'2026-12-13');old=r['review_sha256'];p=self.d/'transcript.csv';p.write_bytes(self.paths[2].read_bytes()+b'fictional-learner-a,fictional-course-a,fictional-v2,2026-12-13,100\n')
    self.add(1,self.paths[:2]+[p]);new=self.s.review(2,'2026-12-13')
    self.assertEqual(new['result']['courses'][0]['actions'],{'current':1})
    with self.assertRaises(ValueError):self.s.approve(old)
 def test_old_approved_remains_replayable(self):
    self.add();old=self.s.review(1,'2026-12-13')['review_sha256'];self.s.approve(old)
    p=self.d/'transcript.csv';p.write_bytes(self.paths[2].read_bytes()+b'fictional-learner-a,fictional-course-a,fictional-v2,2026-12-13,100\n')
    self.add(1,self.paths[:2]+[p]);f=self.d/'old.zip';self.s.export(old,f);self.assertTrue(self.s.verify(old,f)['verified'])
 def test_pins_and_fictional_validation(self):
    with self.assertRaises(ValueError):self.s.intake(0,self.paths,['0'*64]*3,'2026-12-13')
    q=self.d/'roster.csv';q.write_text('person_id,role_id\nreal-person,fictional-role-a\n')
    with self.assertRaises(ValueError):self.add(paths=[self.paths[0],q,self.paths[2]])
    self.assertEqual(self.s.list()['packets'],[])
 def test_duplicate_and_stale(self):
    self.add()
    with self.assertRaises(ValueError):self.add(0)
    with self.assertRaises(ValueError):self.add(1)
    with self.assertRaises(ValueError):self.s.review(True,'2026-12-13')
 def test_rehashed_corrupt_review(self):
    self.add();k=self.s.review(1,'2026-12-13')['review_sha256']
    with sqlite3.connect(self.s.db) as c:
      x=parse(c.execute('SELECT body FROM reviews').fetchone()[0]);x['result']['participants']=True;b=enc(x);c.execute('UPDATE reviews SET id=?,body=?',(sha(b),b));self.s.reseal(c)
    with self.assertRaises(ValueError):self.s.list()
 def test_corrupt_approval(self):
    self.add();k=self.s.review(1,'2026-12-13')['review_sha256'];self.s.approve(k)
    with sqlite3.connect(self.s.db) as c:
      x=parse(c.execute('SELECT body FROM approvals').fetchone()[0]);x['revision']=True;b=enc(x);c.execute('UPDATE approvals SET body=?,h=?',(b,sha(b)));self.s.reseal(c)
    with self.assertRaises(ValueError):self.s.list()
 def test_corrupt_packet(self):
    self.add()
    with sqlite3.connect(self.s.db) as c:c.execute("UPDATE packets SET h='bad'")
    with self.assertRaises(ValueError):self.s.list()
 def test_latest_packet_deleted_never_revives_stale_review(self):
    self.add();old=self.s.review(1,'2026-12-13')['review_sha256']
    p=self.d/'transcript.csv';p.write_bytes(self.paths[2].read_bytes()+b'fictional-learner-a,fictional-course-a,fictional-v2,2026-12-13,100\n')
    self.add(1,self.paths[:2]+[p])
    with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM packets WHERE rev=2')
    with self.assertRaises(ValueError):self.s.approve(old)
    with self.assertRaises(ValueError):self.s.list()
    with self.assertRaises(ValueError):self.add(1,self.paths[:2]+[p])
 def test_deleted_approval_cannot_repeat(self):
    self.add();k=self.s.review(1,'2026-12-13')['review_sha256'];self.s.approve(k)
    with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM approvals WHERE id=?',(k,))
    with self.assertRaises(ValueError):self.s.approve(k)
    with self.assertRaises(ValueError):self.s.export(k,self.d/'out.zip')
 def test_deleted_review_detected(self):
    self.add();k=self.s.review(1,'2026-12-13')['review_sha256']
    with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM reviews WHERE id=?',(k,))
    with self.assertRaises(ValueError):self.s.list()
    with self.assertRaises(ValueError):self.s.review(1,'2026-12-13')
 def test_pin_deleted_detected(self):
    self.add()
    with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM workspace_pin')
    with self.assertRaises(ValueError):self.s.list()
 def test_unpinned_old_schema_refused(self):
    with sqlite3.connect(self.s.db) as c:c.execute('DROP TABLE workspace_pin')
    with self.assertRaises(sqlite3.Error):self.s.list()
if __name__=='__main__':unittest.main()
