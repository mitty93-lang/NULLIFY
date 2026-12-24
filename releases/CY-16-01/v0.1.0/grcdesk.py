# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Local GRC workspace: policies, controls, evidence, risks, remediation, reporting."""
import argparse, csv, datetime as dt, hashlib, html, io, json, os, pathlib, re, sqlite3, stat, sys, tempfile, zipfile
from upstream import policy_line, evidence_review, evidence_binder, board_pulse
CREDIT="NULLIFY GRC Desk | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
VERSION="0.1.0"
MAX_FILE=2*1024*1024
CAP=16*1024*1024
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
H=lambda b:hashlib.sha256(b).hexdigest()
SCHEMA="""
CREATE TABLE meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);
CREATE TABLE controls(id TEXT PRIMARY KEY, title TEXT NOT NULL, owner TEXT, state TEXT NOT NULL CHECK(state IN ('active','retired')), max_age_days INTEGER NOT NULL CHECK(max_age_days BETWEEN 1 AND 3650));
CREATE TABLE policies(id TEXT PRIMARY KEY,title TEXT NOT NULL,owner TEXT,next_review TEXT NOT NULL, controls TEXT NOT NULL);
CREATE TABLE evidence(id TEXT PRIMARY KEY COLLATE NOCASE,control_id TEXT NOT NULL REFERENCES controls(id), observed_on TEXT NOT NULL, source_name TEXT NOT NULL, sha256 TEXT NOT NULL, content BLOB NOT NULL, status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')), reviewer TEXT, note TEXT, reviewed_on TEXT);
CREATE TABLE risks(id TEXT PRIMARY KEY,control_id TEXT NOT NULL REFERENCES controls(id),title TEXT NOT NULL,owner TEXT NOT NULL,likelihood INTEGER NOT NULL,impact INTEGER NOT NULL, response TEXT NOT NULL,due_on TEXT NOT NULL,status TEXT NOT NULL,decision_by TEXT,decision_on TEXT,expires_on TEXT,note TEXT);
CREATE TABLE actions(id TEXT PRIMARY KEY,risk_id TEXT NOT NULL REFERENCES risks(id),title TEXT NOT NULL,owner TEXT NOT NULL,due_on TEXT NOT NULL,status TEXT NOT NULL,evidence_id TEXT REFERENCES evidence(id), closed_by TEXT, closed_on TEXT);
CREATE TABLE snapshots(period TEXT PRIMARY KEY,as_of TEXT NOT NULL,counts TEXT NOT NULL);
CREATE TABLE journal(seq INTEGER PRIMARY KEY,at TEXT NOT NULL,kind TEXT NOT NULL,details TEXT NOT NULL,prev TEXT NOT NULL,digest TEXT NOT NULL UNIQUE);
"""
def dump(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def get_id(x):
    if not isinstance(x,str) or not ID.fullmatch(x): raise ValueError("invalid ID: "+repr(x))
    return x
def txt(x,n=500):
    if not isinstance(x,str) or not x.strip() or len(x)>n or any(ord(c)<32 and c not in "\n\t" for c in x): raise ValueError("invalid nonempty text")
    return x.strip()
def day(x):
    return evidence_review.date_value(x).isoformat()
def bounded(x,lo=1,hi=5):
    if type(x) is not int or not lo<=x<=hi: raise ValueError(f"expected integer {lo}–{hi}")
    return x
def exact(x,fields):
    if not isinstance(x,dict) or set(x)!=set(fields.split()): raise ValueError("expected fields "+fields)
def readfile(p,limit=MAX_FILE):
    p=pathlib.Path(p)
    if p.is_symlink(): raise ValueError("symbolic links not supported")
    fd=os.open(p,os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0))
    with os.fdopen(fd,'rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): raise ValueError("ordinary file required")
        b=f.read(limit+1)
    if len(b)>limit:raise ValueError("input exceeds size limit")
    return b
def out_file(p,b):
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_BINARY',0),0o600)
    with os.fdopen(fd,'wb') as f:f.write(b)
def connect(path):
    p=pathlib.Path(path).resolve()
    if not p.is_file(): raise ValueError("workspace not found; run init")
    con=sqlite3.connect(p,timeout=5);con.row_factory=sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA busy_timeout=5000")
    con.execute("PRAGMA trusted_schema=OFF")
    if con.execute("SELECT v FROM meta WHERE k='schema'").fetchone()[0]!='1':raise ValueError("unsupported workspace")
    return con
def records(con,q,params=()):return [dict(r) for r in con.execute(q,params)]
def one(con,table,id):
    # Table values are internal constants, IDs are parameters.
    r=con.execute(f"SELECT * FROM {table} WHERE id=?",(get_id(id),)).fetchone()
    if r is None:raise ValueError(f"unknown {table}: {id}")
    return dict(r)
def journal(con,kind,details):
    r=con.execute("SELECT seq,digest FROM journal ORDER BY seq DESC LIMIT 1").fetchone()
    seq,prev=(r['seq']+1,r['digest']) if r else (1,'0'*64)
    at=dt.datetime.now(dt.timezone.utc).isoformat(timespec='microseconds')
    details=dump(details)
    digest=H(dump([seq,at,kind,details,prev]).encode())
    con.execute("INSERT INTO journal VALUES(?,?,?,?,?,?)",(seq,at,kind,details,prev,digest))
def verify(con):
    integrity=con.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity!='ok' or con.execute("PRAGMA foreign_key_check").fetchone():raise ValueError("database integrity check failed")
    prev='0'*64
    for n,r in enumerate(records(con,"SELECT * FROM journal ORDER BY seq"),1):
        if r['seq']!=n or r['prev']!=prev or H(dump([n,r['at'],r['kind'],r['details'],prev]).encode())!=r['digest']:raise ValueError("journal chain mismatch")
        prev=r['digest']
    for r in con.execute("SELECT id,sha256,content FROM evidence"):
        if H(r['content'])!=r['sha256']:raise ValueError("evidence digest mismatch: "+r['id'])
    return {"journal_tip":prev,"journal_events":con.execute("SELECT count(*) FROM journal").fetchone()[0],"evidence_count":con.execute("SELECT count(*) FROM evidence").fetchone()[0],"result":"verified"}
def create(path,name):
    p=pathlib.Path(path)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)
    try:
        con=sqlite3.connect(p);con.executescript(SCHEMA)
        con.execute("INSERT INTO meta VALUES('schema','1')")
        con.execute("INSERT INTO meta VALUES('project',?)",(txt(name,120),))
        journal(con,'create',{'project':name});con.commit();con.close()
    except Exception:
        p.unlink();raise
def import_register(con,doc):
    exact(doc,'controls policies')
    if any(not isinstance(v,list) or len(v)>10000 for v in doc.values()):raise ValueError("invalid register arrays")
    existing={r['id'] for r in con.execute("SELECT id FROM controls")}
    seen=set()
    for c in doc['controls']:
        exact(c,'id title owner state max_age_days')
        i=get_id(c['id']);owner=get_id(c['owner']) if c['owner'] is not None else None
        if i in seen or c['state'] not in ('active','retired'):raise ValueError("duplicate control or invalid state")
        seen.add(i)
        con.execute("INSERT INTO controls VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET title=excluded.title,owner=excluded.owner,state=excluded.state,max_age_days=excluded.max_age_days",
                    (i,txt(c['title']),owner,c['state'],bounded(c['max_age_days'],1,3650)))
    existing|=seen
    seen=set()
    for p in doc['policies']:
        exact(p,'id title owner next_review controls')
        i=get_id(p['id']);owner=get_id(p['owner']) if p['owner'] is not None else None
        if i in seen or not isinstance(p['controls'],list) or len(p['controls'])>500:raise ValueError("invalid policy")
        seen.add(i);refs=list(map(get_id,p['controls']))
        if len(set(refs))!=len(refs):raise ValueError("duplicate policy control reference")
        # Unknown links are retained as explicit gaps in the underlying register analysis.
        con.execute("INSERT INTO policies VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET title=excluded.title,owner=excluded.owner,next_review=excluded.next_review,controls=excluded.controls",(i,txt(p['title']),owner,day(p['next_review']),dump(refs)))
    journal(con,'register_import',{'digest':H(dump(doc).encode()),'controls':len(doc['controls']),'policies':len(doc['policies'])})
def evidence_add(con,a):
    one(con,'controls',a.control)
    b=readfile(a.file)
    size=con.execute("SELECT coalesce(sum(length(content)),0) FROM evidence").fetchone()[0]
    if size+len(b)>CAP:raise ValueError("workspace evidence cap exceeded")
    con.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?,'pending',NULL,NULL,NULL)",(get_id(a.id),a.control,day(a.observed_on),txt(pathlib.Path(a.file).name,120),H(b),b))
    journal(con,'evidence_import',{'id':a.id,'sha256':H(b),'control':a.control,'observed_on':a.observed_on})
def evidence_decide(con,a):
    e=one(con,'evidence',a.id); a.id=e['id']; review=day(a.on)
    if review<e['observed_on']:raise ValueError("review precedes observation")
    if e['status']==a.decision:raise ValueError("decision unchanged")
    if e['reviewed_on'] and review<e['reviewed_on']:raise ValueError("decision predates previous review")
    if a.decision=='rejected' and con.execute("SELECT 1 FROM actions WHERE evidence_id=? AND status='closed'",(a.id,)).fetchone():raise ValueError("reopen dependent actions before rejecting evidence")
    con.execute("UPDATE evidence SET status=?,reviewer=?,note=?,reviewed_on=? WHERE id=?",(a.decision,get_id(a.reviewer),txt(a.note),review,a.id))
    journal(con,'evidence_decision',{'id':a.id,'previous':e['status'],'decision':a.decision,'reviewer':a.reviewer,'on':review,'note':a.note})
def risk_add(con,a):
    one(con,'controls',a.control)
    con.execute("INSERT INTO risks VALUES(?,?,?,?,?,?,?,?,'open',NULL,NULL,NULL,NULL)",(get_id(a.id),a.control,txt(a.title),get_id(a.owner),bounded(a.likelihood),bounded(a.impact),a.response,day(a.due_on)))
    journal(con,'risk_open',{'id':a.id,'control':a.control})
def risk_decide(con,a):
    r=one(con,'risks',a.id);on=day(a.on)
    if r['decision_on'] and on<r['decision_on']:raise ValueError("decision predates last decision")
    if a.decision==r['status']:raise ValueError("decision unchanged")
    expires=None
    if a.decision=='accepted':
        if not a.expires_on or day(a.expires_on)<=on:raise ValueError("accepted risk requires future expiry date")
        expires=a.expires_on
    elif a.expires_on:raise ValueError("expiry only for acceptance")
    if a.decision=='resolved':
        n=con.execute("SELECT count(*) FROM actions WHERE risk_id=?",(a.id,)).fetchone()[0]
        open_n=con.execute("SELECT count(*) FROM actions WHERE risk_id=? AND (status!='closed' OR closed_on IS NULL OR closed_on>?)",(a.id,on)).fetchone()[0]
        if n<1 or open_n:raise ValueError("resolution requires evidence-linked remediation closed by the resolution date")
    con.execute("UPDATE risks SET status=?,decision_by=?,decision_on=?,expires_on=?,note=? WHERE id=?",(a.decision,get_id(a.by),on,expires,txt(a.note),a.id))
    journal(con,'risk_decision',{'id':a.id,'previous':r['status'],'decision':a.decision,'by':a.by,'on':on,'expires':expires,'note':a.note})
def action_add(con,a):
    r=one(con,'risks',a.risk)
    if r['status']=='resolved':raise ValueError("reopen the risk before assigning action")
    con.execute("INSERT INTO actions VALUES(?,?,?,?,?,'open',NULL,NULL,NULL)",(get_id(a.id),a.risk,txt(a.title),get_id(a.owner),day(a.due_on)))
    journal(con,'action_open',{'id':a.id,'risk':a.risk})
def action_decide(con,a):
    action=one(con,'actions',a.id);r=one(con,'risks',action['risk_id'])
    if r['status']=='resolved':raise ValueError("reopen the risk before changing an action")
    if action['status']==a.decision:raise ValueError("decision unchanged")
    on=day(a.on);by=get_id(a.by)
    if action['closed_on'] and on<action['closed_on']:raise ValueError("decision predates previous closure")
    if a.decision=='closed':
        if not a.evidence:raise ValueError("approved evidence required for closure")
        e=one(con,'evidence',a.evidence)
        if e['status']!='approved' or e['control_id']!=r['control_id'] or day(e['reviewed_on'])>on:raise ValueError("closure needs approved same-control evidence reviewed by closure date")
        a.evidence=e['id']
    elif a.evidence:raise ValueError("evidence only for close")
    con.execute("UPDATE actions SET status=?,evidence_id=?,closed_by=?,closed_on=? WHERE id=?",(a.decision,a.evidence if a.decision=='closed' else None,by if a.decision=='closed' else None,on if a.decision=='closed' else None,a.id))
    journal(con,'action_decision',{'id':a.id,'previous':action['status'],'decision':a.decision,'evidence':a.evidence,'by':by,'on':on})
def report(con,as_of):
    current=day(as_of)
    integrity=verify(con)
    controls=records(con,"SELECT * FROM controls ORDER BY id")
    policies=records(con,"SELECT * FROM policies ORDER BY id")
    ev=records(con,"SELECT id,control_id,observed_on,source_name,sha256,status,reviewer,note,reviewed_on,length(content) bytes FROM evidence ORDER BY id")
    # Snapshot reports use current workspace state; as_of is the freshness/calendar analysis date, not historical replay.
    p=policy_line.evaluate({'controls':[{k:c[k] for k in ('id','state','owner')} for c in controls],'policies':[{'id':x['id'],'owner':x['owner'],'next_review':x['next_review'],'controls':json.loads(x['controls'])} for x in policies]},current)
    control_map={c['id']:c for c in controls}
    active={c['id'] for c in controls if c['state']=='active'}
    reviewed=[{k:e[k] for k in ('id','control_id','observed_on')} for e in ev if e['status']=='approved' and e['control_id'] in active and e['observed_on']<=current and e['reviewed_on']<=current]
    freshness=evidence_review.review({'controls':[{'id':c['id'],'max_age_days':c['max_age_days']} for c in controls if c['id'] in active],'evidence':reviewed},dt.date.fromisoformat(current),7)
    risks=records(con,"SELECT * FROM risks ORDER BY id"); actions=records(con,"SELECT * FROM actions ORDER BY id")
    for r in risks:
        r['score']=r['likelihood']*r['impact'];r['risk_status']='acceptance_expired' if r['status']=='accepted' and r['expires_on']<current else r['status']
        r['is_overdue']=r['risk_status'] in ('open','acceptance_expired') and r['due_on']<current
    for a in actions:a['is_overdue']=a['status']=='open' and a['due_on']<current
    risks.sort(key=lambda r:(r['risk_status']=='resolved',-r['score'],r['id']))
    count={'policy_clean':sum(not x['issues'] for x in p['policies']),'policy_total':len(p['policies']),'fresh_controls':freshness['summary']['current']+freshness['summary']['due_soon'],'active_controls':len(active),'actions_closed':sum(a['status']=='closed' for a in actions),'actions_total':len(actions)}
    next_actions=[]
    for x in p['policies']:
        for issue in x['issues']:next_actions.append({'kind':'policy','id':x['id'],'owner':x['owner'],'due':x['next_review'],'issue':issue})
    for x in freshness['controls']:
        if x['status']!='current':
            c=control_map[x['control_id']]
            next_actions.append({'kind':'evidence','id':c['id'],'owner':c['owner'],'due':x.get('current_through',current),'issue':x['status']})
    for x in risks:
        if x['risk_status'] in ('open','acceptance_expired'):next_actions.append({'kind':'risk','id':x['id'],'owner':x['owner'],'due':x['due_on'],'issue':x['risk_status']})
    for x in actions:
        if x['status']=='open':next_actions.append({'kind':'action','id':x['id'],'owner':x['owner'],'due':x['due_on'],'issue':'open'})
    next_actions.sort(key=lambda x:(x['due'],x['kind'],x['id'],x['issue']))
    return {'project':con.execute("SELECT v FROM meta WHERE k='project'").fetchone()[0],'as_of':current,'assessment_scope':'Current saved records; no independent certification, native host acquisition or continuous monitoring','workspace_integrity':integrity,'policy_review':p,'control_freshness':freshness,'controls':controls,'evidence':ev,'risks':risks,'actions':actions,'counts':count,'worklist':next_actions}
def save_snapshot(con,a):
    result=report(con,a.as_of)
    con.execute("INSERT INTO snapshots VALUES(?,?,?)",(get_id(a.period),result['as_of'],dump(result['counts'])))
    journal(con,'snapshot',{'period':a.period,'as_of':a.as_of,'counts':result['counts']})
def compare(con,current,previous):
    periods={}
    for period in (get_id(current),get_id(previous)):
        r=con.execute("SELECT counts FROM snapshots WHERE period=?",(period,)).fetchone()
        if not r:raise ValueError("unknown period "+period)
        periods[period]=json.loads(r['counts'])
    metrics=[('policy_clean','policy_total'),('fresh_controls','active_controls'),('actions_closed','actions_total')]
    defs=[{'id':k,'owner':'programme-owner','direction':'at_least','target_basis_points':10000} for k,v in metrics]
    measurements=[{'id':k,'period':period,'numerator':counts[k],'denominator':counts[v]} for period,counts in periods.items() for k,v in metrics]
    return board_pulse.calc({'current':current,'previous':previous,'definitions':defs,'measurements':measurements})
def csv_output(rows):
    stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=['kind','id','owner','due','issue']);w.writeheader()
    for row in rows:
        w.writerow({k:("'"+str(v) if str(v).startswith(('=','+','-','@','\t','\r')) else v) for k,v in row.items()})
    return stream.getvalue().encode()
def html_output(r):
    esc=lambda x:html.escape(str(x),quote=True)
    def table(headers,rows):
        return '<table><thead><tr>'+''.join('<th>'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'
    sections=[
        ('Control and policy gaps',table(['Policy','Owner','Review','Issues'],[(p['id'],p['owner'],p['next_review'],', '.join(p['issues']) or 'None') for p in r['policy_review']['policies']])),
        ('Evidence freshness',table(['Control','Status','Current through'],[(x['control_id'],x['status'],x.get('current_through','—')) for x in r['control_freshness']['controls']])),
        ('Risk register',table(['ID','Title','Owner','Score','Status','Due','Acceptance expires'],[(x['id'],x['title'],x['owner'],x['score'],x['risk_status'],x['due_on'],x['expires_on'] or '—') for x in r['risks']])),
        ('Remediation worklist',table(['Kind','ID','Owner','Due','Issue'],[tuple(x[k] for k in ('kind','id','owner','due','issue')) for x in r['worklist']])),
        ('Evidence review inventory',table(['ID','Control','Observed','Status','SHA-256'],[(x['id'],x['control_id'],x['observed_on'],x['status'],x['sha256']) for x in r['evidence']]))]
    head='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GRC Desk report</title><style>body{font:16px system-ui;max-width:1200px;margin:auto;padding:24px;background:#f7f9fb;color:#152a3d}h1{color:#153e63}table{border-collapse:collapse;width:100%;background:white}th,td{border:1px solid #c5d4df;padding:8px;text-align:left;overflow-wrap:anywhere}th{background:#dce9f3}small{display:block}section{overflow-x:auto;margin-bottom:20px}code{overflow-wrap:anywhere}</style>'
    return (head+'<h1>'+esc(r['project'])+' — GRC programme review</h1><p>Review date: '+esc(r['as_of'])+'</p><p>'+esc(r['assessment_scope'])+'</p>' + ''.join('<section><h2>'+esc(k)+'</h2>'+v+'</section>' for k,v in sections)+'<footer><small>'+esc(CREDIT)+'</small></footer></html>').encode()
def zbytes(files):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED) as z:
        for path,b in sorted(files.items()):
            i=zipfile.ZipInfo(path,(2026,12,23,0,0,0));i.external_attr=0o100644<<16;z.writestr(i,b)
    return buf.getvalue()
def export(con,a):
    result=report(con,a.as_of)
    files={'report.json':(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode(),'report.html':html_output(result),'worklist.csv':csv_output(result['worklist']),'journal.json':(dump(records(con,"SELECT * FROM journal ORDER BY seq"))+'\n').encode()}
    if a.include_approved_evidence:
        selected=records(con,"SELECT id,control_id,sha256,content FROM evidence WHERE status='approved' AND reviewed_on<=? ORDER BY id",(result['as_of'],))
        with tempfile.TemporaryDirectory() as t:
            manifest={'bundle':'grcdesk-approved-evidence','evidence':[]};paths=[]
            for e in selected:
                name=e['id']+'.bin';p=pathlib.Path(t)/name;p.write_bytes(e['content']);paths.append(p)
                manifest['evidence'].append({'name':name,'control':e['control_id'],'sha256':e['sha256']})
            if paths: files['approved-evidence.zip']=evidence_binder.bind(manifest,paths)
    files['manifest.json']=(dump({'schema':'nullify.grcdesk.report.v1','attribution':CREDIT,'members':{p:{'sha256':H(b),'bytes':len(b)} for p,b in sorted(files.items())}})+'\n').encode()
    b=zbytes(files);out_file(a.output,b);return {'sha256':H(b),'bytes':len(b),'contents':sorted(files)}
def verify_export(p):
    b=readfile(p,CAP+8*MAX_FILE)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or not {'manifest.json','report.json','report.html','worklist.csv','journal.json'}.issubset(names):raise ValueError("invalid members")
        if set(names)-{'manifest.json','report.json','report.html','worklist.csv','journal.json','approved-evidence.zip'}:raise ValueError("unexpected member")
        if sum(x.file_size for x in z.infolist())>CAP+8*MAX_FILE:raise ValueError("uncompressed size limit")
        m=json.loads(z.read('manifest.json'),object_pairs_hook=evidence_review.unique_keys)
        if m['schema']!='nullify.grcdesk.report.v1' or set(m['members'])!=set(names)-{'manifest.json'}:raise ValueError("invalid manifest")
        for n,s in m['members'].items():
            d=z.read(n)
            if len(d)!=s['bytes'] or H(d)!=s['sha256']:raise ValueError("member mismatch: "+n)
        if 'approved-evidence.zip' in names:
            with zipfile.ZipFile(io.BytesIO(z.read('approved-evidence.zip'))) as evzip:
                en=evzip.namelist()
                if len(en)!=len(set(en)) or 'index.json' not in en or sum(x.file_size for x in evzip.infolist())>CAP+MAX_FILE:raise ValueError("invalid evidence bundle")
                idx=json.loads(evzip.read('index.json'),object_pairs_hook=evidence_review.unique_keys)
                if set(en)!={e['name'] for e in idx['evidence']}|{'index.json'}:raise ValueError("evidence bundle membership mismatch")
                for e in idx['evidence']:
                    if not re.fullmatch(r'evidence/[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\.bin',e['name']):raise ValueError("invalid evidence member")
                    d=evzip.read(e['name'])
                    if H(d)!=e['sha256'] or len(d)!=e['bytes']:raise ValueError("embedded evidence digest mismatch")
    return {'sha256':H(b),'verified_members':len(names)-1}
def parser():
    p=argparse.ArgumentParser(description='NULLIFY GRC Desk — local integrated risk management')
    p.add_argument('--db',default='grcdesk.sqlite3')
    sub=p.add_subparsers(dest='cmd',required=True)
    def cmd(name,fields=(),options=()):
        s=sub.add_parser(name)
        for x in fields:s.add_argument(x)
        for opt,kw in options:s.add_argument(opt,**kw)
        return s
    cmd('init',['project']);cmd('import-register',['source'])
    cmd('evidence-add',['id','control','observed_on','file'])
    s=cmd('evidence-decide',['id','reviewer','on','note']);s.add_argument('decision',choices=['approved','rejected'])
    s=cmd('risk-add',['id','control','title','owner','due_on']);s.add_argument('likelihood',type=int);s.add_argument('impact',type=int);s.add_argument('response',choices=['mitigate','avoid','transfer','accept'])
    s=cmd('risk-decide',['id','by','on','note']);s.add_argument('decision',choices=['open','accepted','resolved']);s.add_argument('--expires-on')
    cmd('action-add',['id','risk','title','owner','due_on'])
    s=cmd('action-decide',['id','by','on']);s.add_argument('decision',choices=['open','closed']);s.add_argument('--evidence')
    cmd('report',['as_of'],[('--html',{}),('--csv',{})]);cmd('snapshot',['period','as_of']);cmd('compare',['current','previous']);cmd('verify')
    cmd('export',['as_of','output'],[('--include-approved-evidence',{'action':'store_true'})]);cmd('verify-export',['file'])
    return p
def main(argv=None):
    print(CREDIT,file=sys.stderr)
    a=parser().parse_args(argv)
    try:
        if a.cmd=='init':create(a.db,a.project);r={'created':True}
        elif a.cmd=='verify-export':r=verify_export(a.file)
        else:
            con=connect(a.db)
            try:
                with con:
                    # Lock writes across processes and keep transitions + journal event atomic.
                    con.execute("BEGIN IMMEDIATE" if a.cmd not in ('report','compare','verify','export') else "BEGIN")
                    dispatch={'evidence-add':evidence_add,'evidence-decide':evidence_decide,'risk-add':risk_add,'risk-decide':risk_decide,'action-add':action_add,'action-decide':action_decide,'snapshot':save_snapshot}
                    if a.cmd in dispatch:dispatch[a.cmd](con,a);r={'ok':True}
                    elif a.cmd=='import-register':import_register(con,json.loads(readfile(a.source),object_pairs_hook=evidence_review.unique_keys));r={'ok':True}
                    elif a.cmd=='verify':r=verify(con)
                    elif a.cmd=='compare':r=compare(con,a.current,a.previous)
                    elif a.cmd=='report':
                        r=report(con,a.as_of)
                        if a.html:out_file(a.html,html_output(r))
                        if a.csv:out_file(a.csv,csv_output(r['worklist']))
                    elif a.cmd=='export':r=export(con,a)
                    else:raise ValueError('unknown command')
            finally:con.close()
        print(json.dumps(r,sort_keys=True,ensure_ascii=False));return 0
    except (ValueError,OSError,sqlite3.Error,KeyError,OverflowError,RecursionError,zipfile.BadZipFile,TypeError) as e:
        print("GRC Desk: "+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
