# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Clean-process acceptance tests, no outside files or hosts."""
import csv, hashlib, io, json, pathlib, sqlite3, subprocess, sys, tempfile, unittest, zipfile
APP=pathlib.Path(__file__).with_name('grcdesk.py')
D='2026-12-23';N='2027-01-23'
class GRCWorkflow(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup)
        self.root=pathlib.Path(self.t.name);self.db=self.root/'org.sqlite'
        self.call('init','Example programme')
        self.register={
            'controls':[{'id':'C1','title':'Evidence retention','owner':'records','state':'active','max_age_days':30},
                        {'id':'C2','title':'Review calendar','owner':None,'state':'active','max_age_days':7},
                        {'id':'C3','title':'Historical policy','owner':'audit','state':'retired','max_age_days':30}],
            'policies':[{'id':'P1','title':'Retention policy','owner':'records','next_review':N,'controls':['C1']},
                        {'id':'P2','title':'Review document','owner':None,'next_review':'2026-12-01','controls':['C2','C3','C4']}]}
        self.write('r.json',json.dumps(self.register));self.call('import-register',self.root/'r.json')
        self.write('fixture.txt','Fictional ordinary evidence record: review completed.')
    def write(self,n,s):
        (self.root/n).write_text(s);return self.root/n
    def call(self,*args,ok=True):
        p=subprocess.run([sys.executable,'-B',str(APP),'--db',str(self.db),*map(str,args)],capture_output=True,text=True,timeout=15)
        self.assertIn('Adam Joseph Rivers',p.stderr)
        if ok:self.assertEqual(p.returncode,0,p.stderr);return json.loads(p.stdout)
        self.assertEqual(p.returncode,2,p.stdout+p.stderr);return p.stderr
    def approve(self,id='E1',control='C1',date=D):
        self.call('evidence-add',id,control,date,self.root/'fixture.txt')
        self.call('evidence-decide',id,'reviewer',date,'Explicit fixture review','approved')
    def risk(self):
        self.call('risk-add','R1','C1','Retention gap','owner',N,4,5,'mitigate')
        self.call('action-add','A1','R1','Restore record','records',N)
    def test_policy_gaps_and_control_freshness(self):
        r=self.call('report',D)
        self.assertEqual(r['counts'],{'policy_clean':1,'policy_total':2,'fresh_controls':0,'active_controls':2,'actions_closed':0,'actions_total':0})
        issues=next(x for x in r['policy_review']['policies'] if x['id']=='P2')['issues']
        self.assertEqual(set(issues),{'policy_owner_missing','review_overdue','unknown_controls','retired_controls','unowned_controls'})
        self.approve()
        r=self.call('report',D);self.assertEqual(r['counts']['fresh_controls'],1)
        self.assertEqual(r['control_freshness']['summary'],{'current':1,'due_soon':0,'stale':0,'missing':1})
    def test_evidence_pending_reject_and_reapprove(self):
        self.call('evidence-add','E1','C1',D,self.root/'fixture.txt')
        self.assertEqual(self.call('report',D)['counts']['fresh_controls'],0)
        self.call('evidence-decide','E1','reviewer',D,'Review failed','rejected')
        self.assertEqual(self.call('report',D)['counts']['fresh_controls'],0)
        self.call('evidence-decide','E1','reviewer',D,'Corrected record','approved')
        self.assertEqual(self.call('report',D)['counts']['fresh_controls'],1)
    def test_freshness_boundary_and_review_date(self):
        self.approve(date='2026-11-23')
        f=lambda d:self.call('report',d)['control_freshness']['summary']
        self.assertEqual(f('2026-12-23')['due_soon'],1)
        self.assertEqual(f('2026-12-24')['stale'],1)
        self.assertEqual(f('2026-11-22')['missing'],2)
    def test_complete_risk_action_workflow(self):
        self.risk();self.approve()
        self.call('risk-decide','R1','lead',D,'Premature close','resolved',ok=False)
        self.call('action-decide','A1','lead',D,'closed',ok=False)
        self.call('action-decide','A1','lead',D,'closed','--evidence','E1')
        self.call('risk-decide','R1','lead',D,'Resolved and reviewed','resolved')
        report=self.call('report',D)
        self.assertEqual(report['risks'][0]['risk_status'],'resolved')
        self.assertEqual(report['risks'][0]['score'],20)
        self.assertEqual(report['actions'][0]['status'],'closed')
        self.call('evidence-decide','E1','reviewer',D,'Reject linked record','rejected',ok=False)
        self.call('risk-decide','R1','lead',D,'New finding','open')
        self.call('action-decide','A1','lead',D,'open')
        self.call('evidence-decide','E1','reviewer',D,'Reject linked record','rejected')
    def test_wrong_control_and_pending_evidence_rejected(self):
        self.risk();self.approve('E2','C2')
        self.call('action-decide','A1','lead',D,'closed','--evidence','E2',ok=False)
        self.call('evidence-add','E1','C1',D,self.root/'fixture.txt')
        self.call('action-decide','A1','lead',D,'closed','--evidence','E1',ok=False)
    def test_risk_resolution_cannot_precede_action_closure(self):
        self.risk();self.approve()
        self.call('action-decide','A1','lead','2026-12-24','closed','--evidence','E1')
        before=self.call('verify')
        self.call('risk-decide','R1','lead',D,'Premature date','resolved',ok=False)
        self.assertEqual(self.call('verify'),before)
        self.call('risk-decide','R1','lead','2026-12-24','Closure verified','resolved')
    def test_case_insensitive_evidence_identity_and_export(self):
        self.approve()
        self.call('evidence-add','e1','C1',D,self.root/'fixture.txt',ok=False)
        self.risk()
        self.call('action-decide','A1','lead',D,'closed','--evidence','e1')
        self.assertEqual(self.call('report',D)['actions'][0]['evidence_id'],'E1')
        self.call('evidence-decide','e1','reviewer',D,'Reject dependent','rejected',ok=False)
        self.call('export',D,self.root/'case.zip','--include-approved-evidence')
        self.assertEqual(self.call('verify-export',self.root/'case.zip')['verified_members'],5)
    def test_accepted_risk_expiry(self):
        self.risk()
        self.call('risk-decide','R1','lead',D,'Owner acceptance','accepted',ok=False)
        self.call('risk-decide','R1','lead',D,'Owner acceptance','accepted','--expires-on',D,ok=False)
        self.call('risk-decide','R1','lead',D,'Owner acceptance','accepted','--expires-on',N)
        self.assertEqual(self.call('report',N)['risks'][0]['risk_status'],'accepted')
        self.assertEqual(self.call('report','2027-01-24')['risks'][0]['risk_status'],'acceptance_expired')
    def test_rollback_on_bad_import(self):
        bad={'controls':[{'id':'NEW','title':'New control','owner':'records','state':'active','max_age_days':1}], 'policies':[{'id':'P','title':'Invalid references','owner':'r','next_review':D,'controls':['NEW','NEW']}]}
        self.write('bad.json',json.dumps(bad))
        before=self.call('verify')
        self.call('import-register',self.root/'bad.json',ok=False)
        self.assertEqual(self.call('verify'),before)
        self.assertNotIn('NEW',[x['id'] for x in self.call('report',D)['controls']])
    def test_explicit_control_link_preservation(self):
        r=self.call('report',D)
        self.assertEqual(next(x for x in r['policy_review']['policies'] if x['id']=='P2')['unknown'],['C4'])
        # Patch without deleting original controls.
        self.write('patch.json',json.dumps({'controls':[{'id':'C4','title':'New policy link','owner':'audit','state':'active','max_age_days':10}],'policies':[]}))
        self.call('import-register',self.root/'patch.json')
        self.assertEqual(len(self.call('report',D)['controls']),4)
    def test_snapshot_comparison(self):
        self.call('snapshot','before',D);self.approve();self.call('snapshot','after',D)
        d=self.call('compare','after','before')
        m=next(x for x in d['metrics'] if x['id']=='fresh_controls')
        self.assertEqual((m['previous_basis_points'],m['current_basis_points'],m['change_basis_points']),(0,5000,5000))
        self.assertEqual(next(x for x in d['metrics'] if x['id']=='actions_closed')['status'],'zero_denominator')
        self.call('snapshot','after',D,ok=False)
    def test_report_html_and_csv_escaping(self):
        self.call('risk-add','R1','C1','<script>alert(1)</script>','owner',N,4,5,'mitigate');self.call('action-add','A1','R1','Restore record','records',N)
        p=self.root/'report.html';c=self.root/'report.csv'
        self.call('report',D,'--html',p,'--csv',c)
        self.assertIn('GRC programme review',p.read_text())
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;',p.read_text());self.assertNotIn('<script>',p.read_text())
        with c.open() as f:rows=list(csv.DictReader(f))
        self.assertEqual({r['kind'] for r in rows},{'policy','evidence','risk','action'})
        self.call('report',D,'--html',p,ok=False)
    def test_export_deterministic_and_exact_evidence(self):
        self.approve();self.call('evidence-add','E2','C2',D,self.root/'fixture.txt')
        p=self.root/'audit.zip';q=self.root/'audit2.zip'
        self.call('export',D,p,'--include-approved-evidence')
        self.call('export',D,q,'--include-approved-evidence')
        self.assertEqual(p.read_bytes(),q.read_bytes())
        self.assertEqual(self.call('verify-export',p)['verified_members'],5)
        with zipfile.ZipFile(p) as z:
            manifest=json.loads(z.read('manifest.json'))
            for k,v in manifest['members'].items():self.assertEqual(hashlib.sha256(z.read(k)).hexdigest(),v['sha256'])
            with zipfile.ZipFile(io.BytesIO(z.read('approved-evidence.zip'))) as e:
                self.assertEqual(e.read('evidence/E1.bin'),(self.root/'fixture.txt').read_bytes())
                self.assertNotIn('evidence/E2.bin',e.namelist())
        self.call('export',D,p,ok=False)
    def test_export_omits_raw_by_default(self):
        self.approve();p=self.root/'report.zip'
        self.call('export',D,p)
        with zipfile.ZipFile(p) as z:self.assertNotIn('approved-evidence.zip',z.namelist())
        self.assertEqual(self.call('verify-export',p)['verified_members'],4)
    def test_export_tamper_rejected(self):
        p=self.root/'report.zip';self.call('export',D,p);q=self.root/'tampered.zip'
        with zipfile.ZipFile(p) as src,zipfile.ZipFile(q,'w') as dst:
            for n in src.namelist():dst.writestr(n,b'changed' if n=='report.json' else src.read(n))
        self.call('verify-export',q,ok=False)
    def test_database_integrity_tamper_detected(self):
        self.approve()
        c=sqlite3.connect(self.db);c.execute("UPDATE evidence SET content=X'00' WHERE id='E1'");c.commit();c.close()
        self.call('verify',ok=False)
    def test_journal_integrity_tamper_detected(self):
        c=sqlite3.connect(self.db);c.execute("UPDATE journal SET details='x' WHERE seq=1");c.commit();c.close()
        self.call('verify',ok=False)
    def test_duplicate_evidence_and_bad_rule_rejected(self):
        self.approve()
        self.call('evidence-add','E1','C1',D,self.root/'fixture.txt',ok=False)
        self.call('evidence-add','E3','NO_CONTROL',D,self.root/'fixture.txt',ok=False)
        self.call('evidence-decide','E1','reviewer','2026-12-22','Backdated','rejected',ok=False)
    def test_exclusive_new_workspace_and_unknown_database(self):
        self.call('init','Another',ok=False)
        self.assertEqual(self.call('report',D)['project'],'Example programme')
    def test_concurrent_risk_creation_has_single_winner(self):
        argv=[sys.executable,'-B',str(APP),'--db',str(self.db),'risk-add','CONCURRENT','C1','Fixture','owner',N,'3','4','mitigate']
        procs=[subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]
        for p in procs:p.communicate(timeout=15)
        self.assertEqual(sorted(p.returncode for p in procs),[0,2])
        self.assertEqual(sum(x['id']=='CONCURRENT' for x in self.call('report',D)['risks']),1)
        self.call('verify')
    def test_persistence_across_clean_processes(self):
        self.risk();self.approve();self.call('action-decide','A1','lead',D,'closed','--evidence','E1')
        stats=self.call('verify');self.assertGreaterEqual(stats['journal_events'],7);self.assertEqual(stats['evidence_count'],1)
        self.assertEqual(self.call('report',D)['counts']['actions_closed'],1)
if __name__=='__main__':unittest.main(verbosity=2)
