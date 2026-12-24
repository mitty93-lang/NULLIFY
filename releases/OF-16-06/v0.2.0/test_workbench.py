import json,subprocess,sys,tempfile,unittest,sqlite3,hashlib
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parent
class Workflow(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.d=Path(self.t.name);self.db=self.d/'work.db';self.report=self.d/'report'
  self.call('init',ROOT/'examples/policy.json')
 def tearDown(self):self.t.cleanup()
 def call(self,cmd,*args,ok=True):
  r=subprocess.run([sys.executable,'-B',str(ROOT/'vendor_workbench.py'),cmd,str(self.db),*map(str,args)],capture_output=True,text=True,timeout=10)
  self.assertEqual(r.returncode,0 if ok else 2,r.stderr)
  self.assertIn('Adam Joseph Rivers, CEO & Founder',r.stderr)
  return json.loads(r.stdout) if ok else r
 def submit_all(self):
  for n in ('alpha','beta','gamma'):self.call('submit',ROOT/('examples/'+n+'.json'))
 def review(self):
  self.submit_all();return self.call('review','--as-of','2026-12-24',self.report)
 def rows(self):return {x['vendor']:x for x in json.loads((self.report/'review.json').read_text())['vendors']}
 def test_entire_workflow(self):
  r=self.review();self.assertEqual((r['vendors'],r['advance_review_allowed']),(3,1))
  self.assertEqual(self.call('verify',self.report)['review_sha256'],r['review_sha256'])
  a=self.call('decide',self.report,'Offer-A','advance_review',r['review_sha256'])
  self.assertEqual(a['disposition'],'advance_review')
  self.call('decide',self.report,'Offer-B','defer',r['review_sha256'])
  self.assertEqual(len(self.call('history')['decisions']),2)
  self.call('decide',self.report,'Offer-A','defer',r['review_sha256'],ok=False)
 def test_native_score_and_exception_distinction(self):
  self.review();a,b,c=(self.rows()[n] for n in ['Offer-A','Offer-B','Offer-C'])
  self.assertEqual(Fraction(a['procurement']['weighted_score_min']),69)
  self.assertEqual(Fraction(a['procurement']['weighted_score_max']),89)
  self.assertEqual(a['freshness']['coverage_pct'],80)
  self.assertEqual(a['freshness']['stale'],['documentation'])
  self.assertEqual(b['covenant']['controls'][0]['state'],'accepted_exception')
  self.assertFalse(b['advance_review_allowed']);self.assertFalse(c['advance_review_allowed'])
  self.assertEqual(c['freshness']['missing'],['continuity','documentation'])
 def test_missing_cannot_advance(self):
  r=self.review();self.call('decide',self.report,'Offer-C','advance_review',r['review_sha256'],ok=False)
 def test_exception_cannot_override_gate(self):
  r=self.review();self.call('decide',self.report,'Offer-B','advance_review',r['review_sha256'],ok=False)
 def test_stale_receipt_after_revision(self):
  r=self.review();p=json.loads((ROOT/'examples/alpha.json').read_text());p['revision']=2;f=self.d/'p.json';f.write_text(json.dumps(p));self.call('submit',f)
  self.call('verify',self.report,ok=False);self.call('decide',self.report,'Offer-A','advance_review',r['review_sha256'],ok=False)
  self.assertEqual(len(self.call('history')['packets']),4)
 def test_no_overwrite(self):
  r=self.review();p=(self.report/'review.json').read_bytes();self.call('review','--as-of','2026-12-24',self.report,ok=False);self.assertEqual(p,(self.report/'review.json').read_bytes())
 def test_duplicate_and_skipped_revision(self):
  self.call('submit',ROOT/'examples/alpha.json');self.call('submit',ROOT/'examples/alpha.json',ok=False)
  p=json.loads((ROOT/'examples/alpha.json').read_text());p['revision']=3;f=self.d/'p.json';f.write_text(json.dumps(p));self.call('submit',f,ok=False)
 def test_future_and_tamper(self):
  self.submit_all();self.call('review','--as-of','2026-12-10',self.report,ok=False);self.assertFalse(self.report.exists())
  r=self.call('review','--as-of','2026-12-24',self.report);(self.report/'summary.csv').write_text('changed')
  self.call('verify',self.report,ok=False);self.call('decide',self.report,'Offer-A','advance_review',r['review_sha256'],ok=False)
 def test_wrong_confirmation(self):
  self.review();self.call('decide',self.report,'Offer-A','advance_review','0'*64,ok=False)
 def test_input_validation(self):
  p=json.loads((ROOT/'examples/alpha.json').read_text());p['evidence'][0]['score']=True;f=self.d/'p.json';f.write_text(json.dumps(p));self.call('submit',f,ok=False)
  f.write_text('{"vendor":"X","vendor":"Y","revision":1,"evidence":[],"exceptions":[]}');self.call('submit',f,ok=False)
  self.assertEqual(self.call('history')['packets'],[])
 def test_report_reproducibility(self):
  self.review();other=self.d/'other';self.call('review','--as-of','2026-12-24',other)
  for n in ['review.json','summary.csv','report.html']:self.assertEqual((self.report/n).read_bytes(),(other/n).read_bytes())
 def test_no_packet_hold(self):
  self.call('review','--as-of','2026-12-24',self.report,ok=False);self.assertFalse(self.report.exists())
 def test_expiry_and_freshness_boundary(self):
  self.submit_all();self.call('review','--as-of','2026-12-24',self.report)
  self.assertEqual(self.rows()['Offer-B']['covenant']['controls'][0]['state'],'accepted_exception')
  other=self.d/'next';self.call('review','--as-of','2026-12-25',other)
  rr={x['vendor']:x for x in json.loads((other/'review.json').read_text())['vendors']}
  self.assertEqual(rr['Offer-B']['covenant']['controls'][0]['state'],'failed_control')
 def test_case_collision_and_policy_frozen(self):
  self.call('submit',ROOT/'examples/alpha.json')
  p=json.loads((ROOT/'examples/alpha.json').read_text());p['vendor']='offer-a';p['revision']=2
  f=self.d/'p.json';f.write_text(json.dumps(p));self.call('submit',f,ok=False)
  self.call('init',ROOT/'examples/policy.json',ok=False)
  self.assertEqual(len(self.call('history')['packets']),1)
 def canonical(self,x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
 def corrupt_decision(self,change,rehash=True):
  with sqlite3.connect(self.db) as c:
   body,digest=c.execute("SELECT body,sha256 FROM decisions WHERE vendor='Offer-A'").fetchone()
   p=json.loads(body);p.update(change);b=self.canonical(p)
   c.execute("UPDATE decisions SET body=?,sha256=? WHERE vendor='Offer-A'",(b,hashlib.sha256(b).hexdigest() if rehash else digest))
 def approved(self):
  r=self.review();self.call('decide',self.report,'Offer-A','advance_review',r['review_sha256']);return r
 def test_fabricated_decision_body_rejected_everywhere(self):
  self.approved();self.corrupt_decision({'vendor':'forged-private','revision':True})
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
  self.call('review','--as-of','2026-12-24',self.d/'corrupt-report',ok=False)
  self.assertFalse((self.d/'corrupt-report').exists())
 def test_boolean_revision_with_other_fields_valid_rejected(self):
  self.approved();self.corrupt_decision({'revision':True})
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
 def test_fabricated_packet_digest_rejected(self):
  self.approved();self.corrupt_decision({'packet_sha256':'0'*64})
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
 def test_decision_row_disposition_and_digest_binding(self):
  self.approved();self.corrupt_decision({'disposition':'defer'})
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
 def test_all_old_packets_validated_even_without_decisions(self):
  self.review();p=json.loads((ROOT/'examples/alpha.json').read_text());p['revision']=2;f=self.d/'p.json';f.write_text(json.dumps(p));self.call('submit',f)
  with sqlite3.connect(self.db) as c:c.execute("UPDATE packets SET sha256=? WHERE vendor='Offer-A' and revision=1",('0'*64,))
  self.call('history',ok=False);self.call('review','--as-of','2026-12-24',self.d/'corrupt',ok=False)
 def test_historical_replay_survives_new_revision_but_detects_rehashed_old_packet(self):
  r=self.approved();p=json.loads((ROOT/'examples/alpha.json').read_text());p['revision']=2;f=self.d/'p.json';f.write_text(json.dumps(p));self.call('submit',f)
  h=self.call('history');self.assertEqual(h['decisions'][0]['revision'],1);self.assertEqual(h['reviews'][0]['sha256'],r['review_sha256']);self.assertEqual(len(h['reviews'][0]['portfolio']),3)
  self.call('review','--as-of','2026-12-24',self.d/'current')
  self.call('verify',self.d/'current')
  with sqlite3.connect(self.db) as c:
   body=c.execute("SELECT body FROM packets WHERE vendor='Offer-A' and revision=1").fetchone()[0];x=json.loads(body);x['evidence'][0]['score']-=1;b=self.canonical(x)
   c.execute("UPDATE packets SET body=?,sha256=? WHERE vendor='Offer-A' and revision=1",(b,hashlib.sha256(b).hexdigest()))
  self.call('history',ok=False);self.call('verify',self.d/'current',ok=False)
 def test_review_body_changed_or_missing_refused(self):
  self.approved()
  with sqlite3.connect(self.db) as c:
   body=c.execute('SELECT body FROM reviews').fetchone()[0];x=json.loads(body);x['vendors'][0]['advance_review_allowed']=False
   c.execute('UPDATE reviews SET body=?',(self.canonical(x),))
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
 def test_rehashed_review_and_decision_still_require_native_replay(self):
  self.approved()
  with sqlite3.connect(self.db) as c:
   oldpin,body=c.execute('SELECT sha256,body FROM reviews').fetchone();x=json.loads(body)
   x['vendors'][0]['advance_review_allowed']=False
   b=self.canonical(x);pin=hashlib.sha256(b).hexdigest()
   c.execute('UPDATE reviews SET sha256=?,body=?',(pin,b))
   raw=c.execute('SELECT body FROM decisions').fetchone()[0];d=json.loads(raw);d['review_sha256']=pin
   v=self.canonical(d);c.execute('UPDATE decisions SET review_sha256=?,body=?,sha256=?',(pin,v,hashlib.sha256(v).hexdigest()))
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
 def test_older_schema_without_snapshot_refused(self):
  self.review()
  with sqlite3.connect(self.db) as c:c.execute("UPDATE meta SET value=? WHERE key='schema'",('nullify.vendor-review-workbench.v1',))
  self.call('history',ok=False);self.call('verify',self.report,ok=False)
if __name__=='__main__':unittest.main()
