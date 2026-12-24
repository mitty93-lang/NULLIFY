"""NULLIFY Vendor Review Workbench — local, operator-declared due diligence."""
# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,csv,datetime,hashlib,html,importlib.util,io,json,os,re,sqlite3,sys
from contextlib import contextmanager
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="nullify.vendor-review-workbench.v2"
ROOT=Path(__file__).resolve().parent
def native(name,sub):
    p=ROOT/'upstream'/sub/(name+'.py')
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
grade=native('vendor_grade','CY-16-05').grade
covenant=native('covenant_review','OF-16-06').review
rank=native('procureweave','OF-20-05').rank
def enc(d):return (json.dumps(d,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('duplicate JSON field')
        out[k]=v
    return out
def read(p,limit=4*1024*1024):
    with Path(p).open('rb') as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError('input too large')
    return b,json.loads(b,object_pairs_hook=unique)
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError('unexpected fields; expected '+k)
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}',x):raise ValueError('invalid opaque identifier')
    return x
def num(x,lo,hi):
    if type(x)is not int or not lo<=x<=hi:raise ValueError('invalid integer')
    return x
def boolean(x):
    if type(x)is not bool:raise ValueError('expected boolean')
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r'\d{4}-\d\d-\d\d',x):raise ValueError('invalid ISO day')
    return datetime.date.fromisoformat(x)
def validate_policy(p):
    fields(p,'policy_id criteria');label(p['policy_id'])
    if not isinstance(p['criteria'],list) or not 1<=len(p['criteria'])<=64:raise ValueError('expected 1–64 criteria')
    ids=set()
    for c in p['criteria']:
        fields(c,'id owner weight minimum required max_age_days permits_exception')
        k=label(c['id']);label(c['owner'])
        if k.casefold() in ids:raise ValueError('duplicate criterion')
        ids.add(k.casefold());num(c['weight'],1,1000);num(c['minimum'],0,100);num(c['max_age_days'],0,3650);boolean(c['required']);boolean(c['permits_exception'])
    if not any(c['required'] for c in p['criteria']):raise ValueError('at least one mandatory criterion required')
    return p
def validate_packet(p,policy):
    fields(p,'vendor revision evidence exceptions');label(p['vendor']);num(p['revision'],1,1000000)
    known={x['id'] for x in policy['criteria']}
    for attr,keys in [('evidence','criterion observed score receipt'),('exceptions','criterion approver expires reference')]:
        if not isinstance(p[attr],list) or len(p[attr])>len(known):raise ValueError('invalid record count')
        seen=set()
        for x in p[attr]:
            fields(x,keys);k=label(x['criterion'])
            if k not in known or k in seen:raise ValueError('unknown or duplicate criterion')
            seen.add(k)
            if attr=='evidence':day(x['observed']);num(x['score'],0,100);label(x['receipt'])
            else:label(x['approver']);day(x['expires']);label(x['reference'])
    return p
def init(db,p):
    p=validate_policy(p);db=Path(db)
    fd=os.open(db,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    try:
        with sqlite3.connect(db) as c:
            c.executescript("CREATE TABLE meta (key TEXT PRIMARY KEY,value BLOB NOT NULL); CREATE TABLE packets(vendor TEXT COLLATE NOCASE,revision INTEGER,body BLOB NOT NULL,sha256 TEXT NOT NULL,PRIMARY KEY(vendor,revision)); CREATE TABLE reviews(sha256 TEXT PRIMARY KEY,body BLOB NOT NULL); CREATE TABLE decisions(vendor TEXT COLLATE NOCASE,review_sha256 TEXT,disposition TEXT NOT NULL,body BLOB NOT NULL,sha256 TEXT NOT NULL,PRIMARY KEY(vendor,review_sha256),FOREIGN KEY(review_sha256) REFERENCES reviews(sha256));")
            c.executemany("INSERT INTO meta VALUES (?,?)",[('schema',SCHEMA),('policy',enc(p)),('policy_sha256',sha(enc(p)))])
    except Exception:
        db.unlink();raise
    return {'policy':p['policy_id'],'policy_sha256':sha(enc(p))}
@contextmanager
def connect(db,write=False):
    p=Path(db)
    if p.is_symlink() or not p.is_file():raise ValueError('existing regular workspace required')
    c=sqlite3.connect(p,timeout=2,isolation_level=None)
    try:
        c.execute('PRAGMA foreign_keys=ON')
        c.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
        meta=dict(c.execute('SELECT key,value FROM meta'))
        if set(meta)!={'schema','policy','policy_sha256'} or meta['schema']!=SCHEMA or sha(meta['policy'])!=meta['policy_sha256']:raise ValueError('workspace metadata mismatch')
        policy=validate_policy(json.loads(meta['policy'],object_pairs_hook=unique))
        if enc(policy)!=meta['policy']:raise ValueError('noncanonical policy')
        validate_state(c,policy)
        yield c,policy
        c.commit()
    except Exception:c.rollback();raise
    finally:c.close()
def submit(db,p):
    with connect(db,True) as (c,policy):
        p=validate_packet(p,policy);name=p['vendor'];rev=p['revision'];existing=c.execute('SELECT vendor,MAX(revision) FROM packets WHERE vendor=?',(name,)).fetchone()
        if existing[1] is not None and existing[0]!=name:raise ValueError('vendor case collision')
        if rev!=(existing[1] or 0)+1:raise ValueError('expected next contiguous revision')
        if c.execute('SELECT COUNT(*) FROM packets').fetchone()[0]>=4096:raise ValueError('workspace packet history cap reached')
        if existing[1] is None and c.execute('SELECT COUNT(DISTINCT vendor) FROM packets').fetchone()[0]>=128:raise ValueError('workspace vendor cap reached')
        body=enc(p);c.execute('INSERT INTO packets VALUES (?,?,?,?)',(name,rev,body,sha(body)))
        return {'vendor':name,'revision':rev,'packet_sha256':sha(body)}
def digest_field(x):
    if not isinstance(x,str) or not re.fullmatch(r'[0-9a-f]{64}',x):raise ValueError('invalid SHA-256 field')
    return x
def bound_body(body,digest):
    digest_field(digest)
    if not isinstance(body,bytes) or sha(body)!=digest:raise ValueError('retained record digest mismatch')
    v=json.loads(body,object_pairs_hook=unique)
    if enc(v)!=body:raise ValueError('noncanonical retained record')
    return v
def packet_history(c,p):
    latest={}; all_packets={}; names={}
    for name,rev,body,digest in c.execute('SELECT vendor,revision,body,sha256 FROM packets ORDER BY vendor,revision'):
        label(name);num(rev,1,1000000)
        x=validate_packet(bound_body(body,digest),p)
        if names.setdefault(name.casefold(),name)!=name or (x['vendor'],x['revision'])!=(name,rev) or rev!=(latest.get(name,({},None))[0].get('revision',0))+1:raise ValueError('packet history mismatch')
        latest[name]=(x,digest);all_packets[name,rev]=(x,digest)
        if len(latest)>128 or len(all_packets)>4096:raise ValueError('packet history bounds')
    return latest,all_packets
def snapshot(c,p,asof):
    recs,_=packet_history(c,p)
    return snapshot_records(p,asof,recs)
def snapshot_records(p,asof,recs):
    at=day(asof);criteria=p['criteria'];by={x['id']:x for x in criteria}
    if not recs:raise ValueError('no vendor packets submitted')
    grades={'criteria':[{k:x[k] for k in ('id','weight','max_age_days','required')} for x in criteria],'vendors':[{'id':n,'owner':'ReviewDesk'} for n in sorted(recs)],'evidence':[]}
    procurement={'criteria':[{k:x[k] for k in ('id','weight','minimum','required')} for x in criteria],'offers':[]};controls={}
    for n,(packet,pin) in sorted(recs.items()):
        ev=[];due=[];fresh=[]
        for x in packet['evidence']:
            age=(at-day(x['observed'])).days;criterion=by[x['criterion']]
            if age<0:raise ValueError('future observation')
            grades['evidence'].append({'vendor':n,'criterion':x['criterion'],'observed':x['observed'],'score':x['score']})
            due.append({'control':x['criterion'],'date':x['observed'],'status':'pass' if x['score']>=criterion['minimum'] else 'fail','reference':x['receipt']})
            if age<=criterion['max_age_days']:fresh.append({k:x[k] for k in ('criterion','score','receipt')})
        procurement['offers'].append({'id':n,'evidence':fresh})
        controls[n]=covenant({'as_of':asof,'requirements':[{'control':x['id'],'owner':x['owner'],'max_age_days':x['max_age_days'],'permits_exception':x['permits_exception']} for x in criteria],'evidence':due,'exceptions':[{'control':x['criterion'],'approver':x['approver'],'expires':x['expires'],'reference':x['reference']} for x in packet['exceptions']]})
    g=grade(grades,asof);r=rank(procurement);gg={x['vendor']:x for x in g['vendors']};rr={x['offer']:x for x in r['offers']}
    vendors=[]
    for n,(packet,pin) in sorted(recs.items()):
        gate=rr[n];due=controls[n]
        mandatory_holds=[x['control'] for x in due['controls'] if by[x['control']]['required'] and not x['state'].startswith('accepted')]
        # An exception may resolve covenant review but never override an independently required score minimum.
        vendors.append({'vendor':n,'revision':packet['revision'],'packet_sha256':pin,'freshness':gg[n],'procurement':gate,'covenant':due,'mandatory_holds':mandatory_holds,'advance_review_allowed':gate['state']=='eligible' and not mandatory_holds})
    return {'schema':SCHEMA,'as_of':asof,'policy_id':p['policy_id'],'policy_sha256':sha(enc(p)),'vendors':vendors}
def validate_state(c,p):
    _,packets=packet_history(c,p)
    reviews={}
    for pin,body in c.execute('SELECT sha256,body FROM reviews ORDER BY sha256'):
        r=bound_body(body,pin)
        fields(r,'schema as_of policy_id policy_sha256 vendors')
        if r['schema']!=SCHEMA or r['policy_id']!=p['policy_id'] or r['policy_sha256']!=sha(enc(p)):raise ValueError('historical review policy mismatch')
        day(r['as_of'])
        if not isinstance(r['vendors'],list) or not 1<=len(r['vendors'])<=128:raise ValueError('invalid review portfolio')
        recs={}
        for v in r['vendors']:
            fields(v,'vendor revision packet_sha256 freshness procurement covenant mandatory_holds advance_review_allowed')
            name=label(v['vendor']);rev=num(v['revision'],1,1000000);digest_field(v['packet_sha256']);boolean(v['advance_review_allowed'])
            if name in recs or (name,rev) not in packets:raise ValueError('review packet unavailable or duplicate')
            pkt,actual=packets[name,rev]
            if actual!=v['packet_sha256']:raise ValueError('historical review packet binding mismatch')
            recs[name]=(pkt,actual)
        if enc(snapshot_records(p,r['as_of'],recs))!=body:raise ValueError('historical review replay mismatch')
        reviews[pin]=r
        if len(reviews)>4096:raise ValueError('review history bounds')
    referenced=set();decisions=[]
    for vendor,pin,disposition,body,digest in c.execute('SELECT vendor,review_sha256,disposition,body,sha256 FROM decisions ORDER BY vendor,review_sha256'):
        label(vendor);digest_field(pin)
        if disposition not in ('advance_review','defer') or pin not in reviews:raise ValueError('decision row mismatch')
        x=bound_body(body,digest)
        fields(x,'vendor revision packet_sha256 review_sha256 as_of disposition')
        label(x['vendor']);num(x['revision'],1,1000000);digest_field(x['packet_sha256']);digest_field(x['review_sha256']);day(x['as_of'])
        if (x['vendor'],x['review_sha256'],x['disposition'])!=(vendor,pin,disposition):raise ValueError('decision body row mismatch')
        r=reviews[pin];row=next((v for v in r['vendors'] if v['vendor']==vendor),None)
        if row is None or x['as_of']!=r['as_of'] or x['revision']!=row['revision'] or x['packet_sha256']!=row['packet_sha256'] or (disposition=='advance_review' and not row['advance_review_allowed']):raise ValueError('decision historically inconsistent')
        referenced.add(pin);decisions.append(x)
        if len(decisions)>4096:raise ValueError('decision history bounds')
    if referenced!=set(reviews):raise ValueError('orphaned historical review')
    return packets,reviews,decisions
def render(result):
    out=io.StringIO();w=csv.writer(out,lineterminator='\n');cols=['vendor','revision','coverage_pct','score_min','score_max','procurement','mandatory_holds','advance_review_allowed'];w.writerow(cols)
    rows=[]
    for v in result['vendors']:
        row=[v['vendor'],v['revision'],v['freshness']['coverage_pct'],v['procurement']['weighted_score_min'],v['procurement']['weighted_score_max'],v['procurement']['state'],';'.join(v['mandatory_holds']),str(v['advance_review_allowed']).lower()];w.writerow(row)
        rows.append('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in row)+'</tr>')
    details=[]
    for v in result['vendors']:
        detail=''.join('<li>'+html.escape(x['control'])+': '+html.escape(x['state'])+'</li>' for x in v['covenant']['controls'])
        missing=', '.join(v['freshness']['missing']) or 'none';stale=', '.join(v['freshness']['stale']) or 'none'
        reasons='; '.join(x['criterion']+' '+x['reason'] for x in v['procurement']['blocked_by']) or 'none'
        details.append('<section><h2>'+html.escape(v['vendor'])+'</h2><p>Missing: '+html.escape(missing)+' · Stale: '+html.escape(stale)+'</p><p>Procurement holds: '+html.escape(reasons)+'</p><ul>'+detail+'</ul></section>')
    doc='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Vendor due diligence review</title><style>body{font:16px system-ui;max-width:1180px;margin:auto;padding:1rem}table{border-collapse:collapse;width:100%}td,th{border:1px solid #aaa;padding:.35rem;text-align:left;overflow-wrap:anywhere}h1{color:#13445b}@media print{tr{break-inside:avoid}}</style><h1>Vendor due diligence review</h1><p>As of '+html.escape(result['as_of'])+' · Policy '+html.escape(result['policy_id'])+'</p><p>Operator-supplied opaque evidence only. Score bounds retain missing/stale weight; exceptions never bypass mandatory score minima. Advance means further internal review, not procurement approval.</p><table><thead><tr>'+''.join('<th scope="col">'+html.escape(x)+'</th>' for x in cols)+'</tr></thead><tbody>'+''.join(rows)+'</tbody></table>'+''.join(details)+'<p>'+CREDIT+'</p></html>'
    return {'review.json':enc(result),'summary.csv':out.getvalue().encode(),'report.html':doc.encode()}
def review(db,asof,out):
    with connect(db) as (c,p):r=snapshot(c,p,asof)
    fs=render(r);out=Path(out);out.mkdir(mode=0o700)
    try:
        for n,b in fs.items():
            with (out/n).open('xb') as f:f.write(b)
    except Exception:
        for n in fs:
            t=out/n
            if t.is_file():t.unlink()
        out.rmdir();raise
    return {'review_sha256':sha(fs['review.json']),'vendors':len(r['vendors']),'advance_review_allowed':sum(x['advance_review_allowed'] for x in r['vendors'])}
def verified(c,p,folder):
    folder=Path(folder);raw,r=read(folder/'review.json',16*1024*1024)
    if not isinstance(r,dict) or 'as_of' not in r:raise ValueError('invalid review')
    fresh=snapshot(c,p,r['as_of']);files=render(fresh)
    for n,b in files.items():
        with (folder/n).open('rb') as f:
            if f.read(len(b)+1)!=b:raise ValueError('review stale or altered')
    return fresh,sha(raw)
def verify(db,folder):
    with connect(db) as (c,p):r,digest=verified(c,p,folder)
    return {'verified':True,'review_sha256':digest,'vendors':len(r['vendors'])}
def decide(db,folder,vendor,disposition,confirmation):
    label(vendor)
    if disposition not in ('advance_review','defer'):raise ValueError('invalid review disposition')
    with connect(db,True) as (c,p):
        r,digest=verified(c,p,folder)
        if digest!=confirmation:raise ValueError('confirmation does not bind current review')
        row=next((v for v in r['vendors'] if v['vendor']==vendor),None)
        if row is None or disposition=='advance_review' and not row['advance_review_allowed']:raise ValueError('vendor missing or mandatory review gates held')
        rec={'vendor':vendor,'revision':row['revision'],'packet_sha256':row['packet_sha256'],'review_sha256':digest,'as_of':r['as_of'],'disposition':disposition}
        if c.execute('SELECT COUNT(*) FROM decisions').fetchone()[0]>=4096:raise ValueError('decision history cap reached')
        body=enc(r)
        c.execute('INSERT OR IGNORE INTO reviews VALUES (?,?)',(digest,body))
        c.execute('INSERT INTO decisions VALUES (?,?,?,?,?)',(vendor,digest,disposition,enc(rec),sha(enc(rec))))
    return rec
def history(db):
    with connect(db) as(c,p):
        packets,reviews,decisions=validate_state(c,p)
        return {'policy':p['policy_id'],'packets':[{'vendor':n,'revision':r,'sha256':pin} for (n,r),(_,pin) in sorted(packets.items())],'decisions':decisions,'reviews':[{'sha256':pin,'as_of':r['as_of'],'portfolio':[{k:v[k] for k in ('vendor','revision','packet_sha256')} for v in r['vendors']]} for pin,r in sorted(reviews.items())]}
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    for name in ('init','submit','review','verify','decide','history'):
        q=sub.add_parser(name);q.add_argument('db')
        if name in ('init','submit'):q.add_argument('input')
        if name=='review':q.add_argument('--as-of',required=True);q.add_argument('folder')
        if name in ('verify','decide'):q.add_argument('folder')
        if name=='decide':q.add_argument('vendor');q.add_argument('disposition',choices=('advance_review','defer'));q.add_argument('confirmation')
    a=p.parse_args();print(CREDIT,file=sys.stderr)
    try:
        if a.cmd=='init':v=init(a.db,read(a.input)[1])
        elif a.cmd=='submit':v=submit(a.db,read(a.input)[1])
        elif a.cmd=='review':v=review(a.db,a.as_of,a.folder)
        elif a.cmd=='verify':v=verify(a.db,a.folder)
        elif a.cmd=='decide':v=decide(a.db,a.folder,a.vendor,a.disposition,a.confirmation)
        else:v=history(a.db)
        print(json.dumps(v,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,OSError,sqlite3.Error) as e:print('input/state error: '+ascii(str(e)),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
