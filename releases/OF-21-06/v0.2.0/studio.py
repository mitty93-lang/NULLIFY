"""CourseReview Studio: local fictional curriculum review and aggregate evidence."""
import argparse,base64,csv,hashlib,html,io,json,os,re,sqlite3,sys,tempfile,zipfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'native'))
import course_weave as native
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="nullify.course-review.v2"
KINDS=("policy.json","roster.csv","transcript.csv")
CAP=128*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate JSON field")
        o[k]=v
    return o
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite number")))
def read(p):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open('rb') as f:b=f.read(CAP+1)
    if len(b)>CAP:raise ValueError("file exceeds 128 KiB")
    return b
def name(n):
    if type(n)is not str or not re.fullmatch(r'fictional-[A-Za-z0-9][A-Za-z0-9_-]{0,39}',n):raise ValueError("fictional-prefixed opaque identifier required")
    return n
def version(v):
    if type(v)is not int or not 1<=v<=256:raise ValueError("positive integer version required")
    return v
def day(d):return native.day(d)
def source():
    b=read(ROOT/'native/SHA256SUMS')
    for row in b.decode().splitlines():
        h,n=row.split('  ',1);f=ROOT/'native'/n
        if not f.resolve().is_relative_to((ROOT/'native').resolve()) or sha(f.read_bytes())!=h:raise ValueError("native checksum mismatch")
    return sha(b)
def checked_inputs(files):
    if type(files)is not dict or set(files)!=set(KINDS):raise ValueError("three input files required")
    policy=parse(files['policy.json'])
    if type(policy)is not dict or set(policy)!={'courses','roles'} or type(policy['courses'])is not dict or type(policy['roles'])is not dict or not 1<=len(policy['courses'])<=32 or not 1<=len(policy['roles'])<=32:raise ValueError("curriculum limits")
    for k in policy['courses']:name(k)
    for k in policy['roles']:name(k)
    for c in policy['courses'].values():
        if type(c)is not dict or set(c)!={'version','skills','passing_score','valid_days','minutes'} or type(c['skills'])is not list or not 1<=len(c['skills'])<=32:raise ValueError("invalid course")
        name(c['version'])
        for s in c['skills']:name(s)
    for header,n,cols in [(['person_id','role_id'],'roster.csv',2),(['person_id','course_id','version','completed_on','score'],'transcript.csv',3)]:
        rows=csv.reader(io.StringIO(files[n].decode('utf-8-sig'),newline=''),strict=True)
        if next(rows,None)!=header:raise ValueError("incorrect header")
        for i,row in enumerate(rows):
            if i>=1024 or len(row)!=len(header):raise ValueError("row limit or width")
            for cell in row[:cols]:name(cell)
    return policy
def evaluate(files,asof):
    policy=checked_inputs(files);pin=source()
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for n,b in files.items():(d/n).write_bytes(b)
        r=native.report(d/'policy.json',d/'roster.csv',d/'transcript.csv',day(asof))
    # Native per-learner records stay in memory; only aggregate course actions leave this function.
    counts={};minutes=Counter()
    for x in r['participants']:
        for c,v in x['curriculum'].items():
            counts.setdefault(c,Counter())[v['status']]+=1;minutes[c]+=v['estimated_minutes']
    return {"schema":SCHEMA,"source_manifest_sha256":pin,"as_of":asof,"source_sha256":{n:sha(b) for n,b in files.items()},"participants":len(r['participants']),"courses":[{"course":c,"actions":dict(sorted(v.items())),"estimated_minutes":minutes[c]} for c,v in sorted(counts.items())],"roles":r['roles'],"ignored_transcript_rows":r['ignored_transcript_rows'],"scope":"Fictional educational aggregate only; no real-person or employment assessment."}
def packed(files):return enc({n:base64.b64encode(b).decode() for n,b in files.items()})
def unpackage(b):
    obj=parse(b)
    if type(obj)is not dict or set(obj)!=set(KINDS):raise ValueError("invalid packet")
    files={}
    for n,v in obj.items():
        if type(v)is not str:raise ValueError("invalid packet bytes")
        x=base64.b64decode(v,validate=True)
        if len(x)>CAP or base64.b64encode(x).decode()!=v:raise ValueError("invalid packet bytes")
        files[n]=x
    if packed(files)!=b:raise ValueError("noncanonical packet")
    return files
def html_report(o):
    e=lambda x:html.escape(str(x),quote=True)
    items=[]
    for x in o['result']['courses']:
        items.append('<tr><td>'+e(x['course'])+'</td><td>'+e(', '.join(f"{k}: {v}" for k,v in x['actions'].items()))+'</td><td>'+e(x['estimated_minutes'])+'</td></tr>')
    return ('<!doctype html><meta charset=utf-8><title>CourseReview Studio</title><style>body{font:16px system-ui;max-width:850px;margin:2rem auto;padding:1rem}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.5rem}</style><h1>CourseReview Studio — fictional aggregate course review</h1><p>'+e(CREDIT)+'</p><p>Revision '+e(o['revision'])+' · as of '+e(o['result']['as_of'])+' · participants '+e(o['result']['participants'])+'</p><table><thead><tr><th>Course</th><th>Count by action</th><th>Estimated lesson minutes</th></tr></thead><tbody>'+''.join(items)+'</tbody></table><p>Fictional classroom examples only; no individual scores, identities or employment decisions.</p>').encode()
def zip_bytes(o):
    files={'review.json':enc(o),'report.html':html_report(o)}
    buf=io.StringIO();w=csv.writer(buf,lineterminator='\n');w.writerow(['course','action','count','estimated_course_minutes'])
    for c in o['result']['courses']:
        for action,count in c['actions'].items():w.writerow([c['course'],action,count,c['estimated_minutes']])
    files['actions.csv']=buf.getvalue().encode();files['SHA256SUMS']=''.join(f'{sha(b)}  {n}\n' for n,b in sorted(files.items())).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for n,b in sorted(files.items()):
            i=zipfile.ZipInfo(n);i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
    return out.getvalue()
class Studio:
    def __init__(self,db):
        self.db=Path(db)
    def create(self):
        fd=os.open(self.db,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        try:
            with sqlite3.connect(self.db) as c:
                c.executescript('CREATE TABLE workspace_pin(id INTEGER PRIMARY KEY CHECK(id=1),schema TEXT NOT NULL,counts BLOB NOT NULL,digest TEXT NOT NULL); CREATE TABLE packets(rev INTEGER PRIMARY KEY, body BLOB NOT NULL,h TEXT NOT NULL); CREATE TABLE reviews(id TEXT PRIMARY KEY,rev INTEGER,body BLOB NOT NULL); CREATE TABLE approvals(id TEXT PRIMARY KEY,body BLOB NOT NULL,h TEXT NOT NULL);')
                self.reseal(c,initial=True)
        except Exception:self.db.unlink();raise
        return {'created':True}
    def conn(self):
        if self.db.is_symlink() or not self.db.is_file():raise ValueError("existing regular database required")
        return sqlite3.connect(self.db,timeout=10)
    def pin_value(self,c):
        # Bind exact ordered SQLite row values, including bodies, not merely claimed record hashes.
        counts={};hasher=hashlib.sha256()
        for table,query in (("packets","SELECT rev,body,h FROM packets ORDER BY rev"),
                            ("reviews","SELECT id,rev,body FROM reviews ORDER BY id"),
                            ("approvals","SELECT id,body,h FROM approvals ORDER BY id")):
            hasher.update(enc({"table":table}));count=0
            for row in c.execute(query):
                count+=1
                if count>256:raise ValueError("workspace row cap")
                typed=[]
                for x in row:
                    if type(x)is bytes:typed.append({"bytes":base64.b64encode(x).decode()})
                    elif type(x)is int:typed.append({"int":x})
                    elif type(x)is str:typed.append({"str":x})
                    else:raise ValueError("invalid retained row type")
                hasher.update(enc(typed))
            counts[table]=count
        hasher.update(enc(counts))
        return enc(counts),hasher.hexdigest()
    def check_pin(self,c):
        rows=c.execute("SELECT id,schema,counts,digest FROM workspace_pin").fetchall()
        counts,digest=self.pin_value(c)
        if rows!=[(1,SCHEMA,counts,digest)]:raise ValueError("workspace committed counts or digest mismatch")
    def reseal(self,c,initial=False):
        counts,digest=self.pin_value(c)
        if initial:c.execute("INSERT INTO workspace_pin VALUES (1,?,?,?)",(SCHEMA,counts,digest))
        else:
            r=c.execute("UPDATE workspace_pin SET counts=?,digest=? WHERE id=1 AND schema=?",(counts,digest,SCHEMA))
            if r.rowcount!=1:raise ValueError("workspace seal unavailable")
    def state(self,c):
        self.check_pin(c)
        packets={}
        for rev,b,h in c.execute('SELECT rev,body,h FROM packets ORDER BY rev'):
            if rev!=len(packets)+1 or version(rev)!=rev or sha(b)!=h:raise ValueError("packet integrity")
            f=unpackage(b);checked_inputs(f);packets[rev]=(f,h)
        reviews={}
        for k,rev,b in c.execute('SELECT id,rev,body FROM reviews ORDER BY id'):
            if sha(b)!=k or rev not in packets:raise ValueError("review binding")
            o=parse(b)
            if type(o)is not dict or set(o)!={'schema','credit','revision','packet_sha256','result'} or o['schema']!=SCHEMA or o['credit']!=CREDIT or type(o['revision'])is not int or o['revision']!=rev or o['packet_sha256']!=packets[rev][1]:raise ValueError("review schema")
            if enc(o)!=b or enc(evaluate(packets[rev][0],o['result']['as_of']))!=enc(o['result']):raise ValueError("review native replay mismatch")
            reviews[k]=o
            if len(reviews)>256:raise ValueError("review cap")
        approvals={}
        for k,b,h in c.execute('SELECT id,body,h FROM approvals ORDER BY id'):
            if sha(b)!=h or k not in reviews:raise ValueError("approval binding")
            o=parse(b)
            if enc(o)!=b or type(o)is not dict or set(o)!={'review_sha256','revision','disposition'} or o['review_sha256']!=k or type(o['revision'])is not int or o['revision']!=reviews[k]['revision'] or o['disposition']!='reviewed_aggregate':raise ValueError("approval schema")
            approvals[k]=o
        return packets,reviews,approvals
    def intake(self,expected,paths,pins,asof):
        if type(expected)is not int or not 0<=expected<256:raise ValueError("expected revision")
        f={n:read(path) for n,path in zip(KINDS,paths)}
        if any(sha(f[n])!=pin for n,pin in zip(KINDS,pins)):raise ValueError("exact source pin mismatch")
        evaluate(f,asof);b=packed(f);h=sha(b)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');p,_,_=self.state(c)
            if len(p)!=expected or (p and p[len(p)][1]==h):raise ValueError("stale or duplicate intake")
            c.execute('INSERT INTO packets VALUES(?,?,?)',(expected+1,b,h));self.reseal(c)
        return {'revision':expected+1,'packet_sha256':h}
    def list(self):
        with self.conn() as c:
            c.execute('BEGIN');p,r,a=self.state(c)
            return {'packets':[{'revision':v,'sha256':h} for v,(_,h) in p.items()],'reviews':[{'id':k,'revision':o['revision'],'approved':k in a} for k,o in r.items()]}
    def review(self,rev,asof):
        version(rev)
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');p,r,a=self.state(c)
            if rev not in p:raise ValueError("unknown revision")
            o={'schema':SCHEMA,'credit':CREDIT,'revision':rev,'packet_sha256':p[rev][1],'result':evaluate(p[rev][0],asof)}
            b=enc(o);k=sha(b)
            if k not in r:
                if len(r)>=256:raise ValueError("review cap")
                c.execute('INSERT INTO reviews VALUES (?,?,?)',(k,rev,b));self.reseal(c)
        return {'review_sha256':k,'result':o['result'],'revision':rev}
    def approve(self,k):
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE');p,r,a=self.state(c)
            if k not in r or k in a or r[k]['revision']!=len(p):raise ValueError("unknown, stale or duplicate approval")
            o={'review_sha256':k,'revision':r[k]['revision'],'disposition':'reviewed_aggregate'};b=enc(o)
            c.execute('INSERT INTO approvals VALUES(?,?,?)',(k,b,sha(b)));self.reseal(c)
        return o
    def bundle(self,k):
        with self.conn() as c:
            c.execute('BEGIN');_,r,a=self.state(c)
            if k not in a:raise ValueError("approval required")
            return zip_bytes(r[k])
    def export(self,k,path):
        b=self.bundle(k)
        with Path(path).open('xb') as f:f.write(b)
        return {'sha256':sha(b),'review_sha256':k}
    def verify(self,k,path):
        b=self.bundle(k)
        with Path(path).open('rb') as f:
            if f.read(len(b)+1)!=b:raise ValueError("archive mismatch")
        return {'verified':True,'review_sha256':k,'sha256':sha(b)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('db');q=p.add_subparsers(dest='cmd',required=True)
    q.add_parser('init');q.add_parser('list')
    a=q.add_parser('intake');a.add_argument('expected',type=int);a.add_argument('asof');a.add_argument('files',nargs=3);a.add_argument('pins',nargs=3)
    a=q.add_parser('review');a.add_argument('revision',type=int);a.add_argument('asof')
    a=q.add_parser('approve');a.add_argument('digest')
    for n in ('export','verify'):
        a=q.add_parser(n);a.add_argument('digest');a.add_argument('path')
    x=p.parse_args()
    try:
        s=Studio(x.db)
        if x.cmd=='init':r=s.create()
        elif x.cmd=='list':r=s.list()
        elif x.cmd=='intake':r=s.intake(x.expected,x.files,x.pins,x.asof)
        elif x.cmd=='review':r=s.review(x.revision,x.asof)
        elif x.cmd=='approve':r=s.approve(x.digest)
        else:r=getattr(s,x.cmd)(x.digest,x.path)
        print(enc(r).decode(),end="")
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error,UnicodeError,RecursionError,csv.Error,OverflowError) as e:p.exit(2,f"CourseReview held: {e}\n")
if __name__=='__main__':main()
