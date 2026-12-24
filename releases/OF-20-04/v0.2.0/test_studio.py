import tempfile,unittest,sqlite3,zipfile
from pathlib import Path
from studio import Studio,ROOT,sha,enc,parse
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name);self.s=Studio(self.d/'x.sqlite');self.s.create();self.f=ROOT/'example.json'
 def load(self,expected=0,f=None):
  f=f or self.f;return self.s.intake(expected,f,sha(f.read_bytes()),'2026-02-28')
 def revised(self):
  p=parse(self.f.read_bytes());p["approvals"].append({"policy":"fictional-proof-guide","revision":"fictional-v1","approver":"fictional-team-b","approved_on":"2026-02-28","evidence":"fictional-ack-d"});f=self.d/'v2.json';f.write_bytes(enc(p));return f
 def test_full(self):
  self.load();r=self.s.review(1,'2026-02-28',30);k=r['review_sha256'];res=r['result']
  self.assertEqual(res['held'],2);self.assertEqual(len(res['calendar']),2);self.assertEqual(res['calendar'][0]['due'],'2026-02-28')
  self.assertEqual(res['calendar'][0]['bucket'],'due_today')
  with self.assertRaises(ValueError):self.s.export(k,self.d/'blocked.zip')
  self.s.approve(k);a=self.d/'a.zip';b=self.d/'b.zip';self.s.export(k,a);self.s.export(k,b);self.assertEqual(a.read_bytes(),b.read_bytes());self.assertTrue(self.s.verify(k,a)['verified'])
  with zipfile.ZipFile(a) as z:
   for n in z.namelist():self.assertNotIn(b'fictional-team-',z.read(n));self.assertNotIn(b'fictional-ack-',z.read(n))
   i=z.read('review-calendar.ics');self.assertEqual(i.count(b'BEGIN:VEVENT'),2);self.assertNotIn(b'fictional-proof-guide',i);self.assertNotIn(b'fictional-index-guide',i)
  with self.assertRaises(FileExistsError):self.s.export(k,a)
 def test_revisions(self):
  self.load();old=self.s.review(1,'2026-02-28',30)['review_sha256'];self.s.approve(old);self.load(1,self.revised());r=self.s.review(2,'2026-02-28',30)
  self.assertEqual(r['result']['held'],1);self.assertEqual(len(r['result']['calendar']),3)
  self.s.export(old,self.d/'old.zip');self.assertTrue(self.s.verify(old,self.d/'old.zip')['verified'])
 def test_stale_deleted(self):
  self.load();old=self.s.review(1,'2026-02-28',30)['review_sha256'];self.load(1,self.revised())
  with self.assertRaises(ValueError):self.s.approve(old)
  with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM packets WHERE v=2')
  with self.assertRaises(ValueError):self.s.approve(old)
 def test_deleted_approval(self):
  self.load();old=self.s.review(1,'2026-02-28',30)['review_sha256'];self.s.approve(old)
  with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM approvals')
  with self.assertRaises(ValueError):self.s.approve(old)
 def test_resealed_forgery(self):
  self.load();old=self.s.review(1,'2026-02-28',30)['review_sha256']
  with sqlite3.connect(self.s.db) as c:
   b=parse(c.execute('SELECT body FROM reviews').fetchone()[0]);b['result']['held']=True;b=enc(b);c.execute('UPDATE reviews SET body=?,id=?',(b,sha(b)));self.s.reseal(c)
  with self.assertRaises(ValueError):self.s.list()
 def test_wrong_fields_and_types(self):
  with self.assertRaises(ValueError):self.s.intake(0,self.f,'0'*64,'2026-02-28')
  p=parse(self.f.read_bytes());p['policies'][0]['owner']='real-owner';f=self.d/'bad.json';f.write_bytes(enc(p))
  with self.assertRaises(ValueError):self.load(f=f)
  self.load()
  with self.assertRaises(ValueError):self.s.review(True,'2026-02-28',30)
  with self.assertRaises(ValueError):self.s.review(1,'2026-02-28',True)
 def test_duplicate_and_unpinned(self):
  self.load()
  with self.assertRaises(ValueError):self.load(1)
  with sqlite3.connect(self.s.db) as c:c.execute('DELETE FROM seal')
  with self.assertRaises(ValueError):self.s.list()
if __name__=='__main__':unittest.main()
