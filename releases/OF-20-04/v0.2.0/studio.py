"""Policy Calendar Studio: offline fictional document-review planning."""
import argparse,base64,csv,hashlib,html,io,json,os,re,sqlite3,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'native'/'cadence'),str(ROOT/'native'/'calendar')]
import policy_cadence as cadence
import obligations as cal
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
SCHEMA="nullify.policy-calendar-studio.v1"
CAP=128*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(x):
 d={}
 for k,v in x:
  if k in d:raise ValueError("duplicate key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid JSON constant")))
def fields(o,keys):
 if type(o)is not dict or set(o)!=set(keys.split()):raise ValueError("invalid exact fields")
def ident(n):
 if type(n)is not str or not re.fullmatch("fictional-[A-Za-z0-9][A-Za-z0-9_-]{0,39}",n):raise ValueError("fictional opaque label required")
 return n
def ver(v):
 if type(v)is not int or not 1<=v<=128:raise ValueError("positive edition revision required")
 return v
def read(p):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("regular source required")
 with p.open("rb") as f:b=f.read(CAP+1)
 if len(b)>CAP:raise ValueError("source limit")
 return b
def source_pins():
 result={}
 for d in ("cadence","calendar"):
  root=ROOT/'native'/d;m=(root/'SHA256SUMS').read_bytes()
  for line in m.decode().splitlines():
   h,n=line.split('  ',1);f=root/n
   if not f.resolve().is_relative_to(root.resolve()) or sha(f.read_bytes())!=h:raise ValueError("native source mismatch")
  result[d]=sha(m)
 return result
def packet(raw):
 o=parse(raw);fields(o,"programme policies approvals");ident(o["programme"])
 for key,schema in [("policies","policy owner revision cadence_months"),("approvals","policy revision approver approved_on evidence")]:
  if type(o[key])is not list or len(o[key])>128:raise ValueError("row limit")
  for row in o[key]:
   fields(row,schema)
   for k in row:
    if k not in ("cadence_months","approved_on"):ident(row[k])
 return o
def evaluate(raw,asof,window):
 p=packet(raw);pins=source_pins()
 if type(window)is not int or not 0<=window<=366:raise ValueError("calendar window")
 r=cadence.audit({"as_of":asof,"policies":p["policies"],"approvals":p["approvals"]})
 # Calendar sees only actual dated review obligations; unresolved documentary approvals have no invented due date.
 dated=[{"id":x["policy"],"label":"Document review "+x["policy"],"owner":x["owner"],"due":x["due"],"status":"open","receipt":None} for x in r["schedule"] if x["due"] is not None]
 c=cal.review(dated,cal.day(asof),window);ics=cal.calendar(c,p["programme"])
 return {"schema":SCHEMA,"programme":p["programme"],"source_sha256":sha(raw),"source_manifest_sha256":pins,"as_of":asof,"window_days":window,
         "schedule":[{"policy":x["policy"],"due":x["due"],"state":x["state"]} for x in r["schedule"]],"held":r["held"],
         "calendar":[{"policy":x["id"],"due":x["due"],"bucket":x["bucket"]} for x in c["entries"]],"calendar_sha256":sha(ics),"scope":"Fictional document review administration only."},ics
def report(o):
 r=o["result"];e=lambda x:html.escape(str(x),quote=True)
 lines=['<!doctype html><meta charset=utf-8><title>Policy Calendar Studio</title><style>body{font:16px system-ui;max-width:850px;margin:2rem auto;padding:1rem}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.4rem}</style><h1>Fictional document review calendar</h1><p>'+e(CREDIT)+'</p><p>Programme '+e(r['programme'])+' · as of '+e(r['as_of'])+' · revision '+e(o['revision'])+'</p><table><thead><tr><th>Policy label</th><th>Declared state</th><th>Review due</th></tr></thead><tbody>']
 for x in r['schedule']:lines.append('<tr>'+''.join('<td>'+e(v)+'</td>' for v in (x['policy'],x['state'],x['due'] or 'Unscheduled: missing valid approval'))+'</tr>')
 lines.append('</tbody></table><p>Only dated documentary reviews have calendar entries. No event has been scheduled or sent.</p>')
 return ''.join(lines).encode()
def bundle(o,ics):
 buff=io.StringIO();w=csv.writer(buff,lineterminator="\n");w.writerow(["policy","state","due"])
 for x in o["result"]["schedule"]:w.writerow([x["policy"],x["state"],x["due"] or ""])
 files={"review.json":enc(o),"review.html":report(o),"schedule.csv":buff.getvalue().encode(),"review-calendar.ics":ics}
 files["SHA256SUMS"]="".join(f"{sha(b)}  {n}\n" for n,b in sorted(files.items())).encode()
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w") as z:
  for n,v in sorted(files.items()):
   i=zipfile.ZipInfo(n);i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,v)
 return b.getvalue()
class Studio:
 def __init__(self,db):self.db=Path(db)
 def create(self):
  fd=os.open(self.db,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  try:
   with sqlite3.connect(self.db) as c:
    c.executescript("CREATE TABLE packets(v INTEGER PRIMARY KEY,body BLOB NOT NULL,h TEXT NOT NULL);CREATE TABLE reviews(id TEXT PRIMARY KEY,v INTEGER,body BLOB NOT NULL,ics BLOB NOT NULL); CREATE TABLE approvals(id TEXT PRIMARY KEY,body BLOB NOT NULL);CREATE TABLE seal(id INTEGER PRIMARY KEY,schema TEXT NOT NULL,body TEXT NOT NULL);")
    c.execute("INSERT INTO seal VALUES(1,?,?)",(SCHEMA,self.seal(c)))
  except Exception:self.db.unlink();raise
  return {"created":True}
 def conn(self):
  if self.db.is_symlink() or not self.db.is_file():raise ValueError("existing workspace needed")
  return sqlite3.connect(self.db,timeout=10)
 def seal(self,c):
  h=hashlib.sha256();counts={}
  for n,q in [("packets","SELECT v,body,h FROM packets ORDER BY v"),("reviews","SELECT id,v,body,ics FROM reviews ORDER BY id"),("approvals","SELECT id,body FROM approvals ORDER BY id")]:
   h.update(enc(n));count=0
   for row in c.execute(q):
    count+=1
    if count>128:raise ValueError("workspace record limit")
    vals=[]
    for x in row:
     if type(x)is bytes:vals.append({"b":base64.b64encode(x).decode()})
     elif type(x)is int:vals.append({"i":x})
     elif type(x)is str:vals.append({"s":x})
     else:raise ValueError("retained record type")
    h.update(enc(vals))
   counts[n]=count
  h.update(enc(counts));return json.dumps({"counts":counts,"digest":h.hexdigest()},sort_keys=True)
 def reseal(self,c):
  if c.execute("UPDATE seal SET body=? WHERE id=1 AND schema=?",(self.seal(c),SCHEMA)).rowcount!=1:raise ValueError("unsealed workspace")
 def state(self,c):
  if c.execute("SELECT * FROM seal").fetchall()!=[(1,SCHEMA,self.seal(c))]:raise ValueError("workspace seal mismatch")
  packets={};reviews={};approvals={};programme=None
  for v,b,h in c.execute("SELECT v,body,h FROM packets ORDER BY v"):
   if v!=len(packets)+1 or ver(v)!=v or len(b)>CAP or sha(b)!=h:raise ValueError("packet binding")
   p=packet(b);programme=programme or p["programme"]
   if programme!=p["programme"]:raise ValueError("programme changed")
   packets[v]=(b,h)
  for k,v,b,ics in c.execute("SELECT id,v,body,ics FROM reviews"):
   if v not in packets or sha(b)!=k:raise ValueError("review binding")
   o=parse(b);fields(o,"schema credit revision packet_sha256 result")
   if type(o["revision"])is not int or o["revision"]!=v or o["schema"]!=SCHEMA or o["credit"]!=CREDIT or o["packet_sha256"]!=packets[v][1]:raise ValueError("review schema")
   r,i=evaluate(packets[v][0],o["result"]["as_of"],o["result"]["window_days"])
   if enc(o)!=b or enc(r)!=enc(o["result"]) or ics!=i:raise ValueError("native replay mismatch")
   reviews[k]=(o,ics)
  for k,b in c.execute("SELECT id,body FROM approvals"):
   o=parse(b);fields(o,"review_sha256 revision disposition")
   if k not in reviews or o["review_sha256"]!=k or o["disposition"]!="reviewed_calendar" or type(o["revision"])is not int or o["revision"]!=reviews[k][0]["revision"] or enc(o)!=b:raise ValueError("approval binding")
   approvals[k]=o
  return packets,reviews,approvals
 def intake(self,expected,source,pin,asof):
  if type(expected)is not int or not 0<=expected<128:raise ValueError("invalid revision")
  b=read(source)
  if sha(b)!=pin:raise ValueError("input pin mismatch")
  evaluate(b,asof,30)
  with self.conn() as c:
   c.execute("BEGIN IMMEDIATE");p,r,a=self.state(c)
   if len(p)!=expected or p and (p[expected][1]==pin or packet(p[expected][0])["programme"]!=packet(b)["programme"]):raise ValueError("stale, duplicate or different programme")
   c.execute("INSERT INTO packets VALUES(?,?,?)",(expected+1,b,pin));self.reseal(c)
  return {"revision":expected+1,"source_sha256":pin}
 def list(self):
  with self.conn() as c:
   c.execute("BEGIN");p,r,a=self.state(c)
   return {"packets":[{"revision":v,"sha256":h} for v,(_,h) in sorted(p.items())],"reviews":[{"id":k,"revision":o["revision"],"approved":k in a} for k,(o,_) in sorted(r.items())]}
 def review(self,v,asof,window):
  ver(v)
  with self.conn() as c:
   c.execute("BEGIN IMMEDIATE");p,r,a=self.state(c)
   if v not in p:raise ValueError("unknown revision")
   result,ics=evaluate(p[v][0],asof,window);o={"schema":SCHEMA,"credit":CREDIT,"revision":v,"packet_sha256":p[v][1],"result":result};b=enc(o);k=sha(b)
   if k not in r:
    if len(r)>=128:raise ValueError("review cap")
    c.execute("INSERT INTO reviews VALUES(?,?,?,?)",(k,v,b,ics));self.reseal(c)
  return {"review_sha256":k,"result":result}
 def approve(self,k):
  with self.conn() as c:
   c.execute("BEGIN IMMEDIATE");p,r,a=self.state(c)
   if k not in r or k in a or r[k][0]["revision"]!=len(p):raise ValueError("unknown, stale or already acknowledged")
   o={"review_sha256":k,"revision":r[k][0]["revision"],"disposition":"reviewed_calendar"};c.execute("INSERT INTO approvals VALUES(?,?)",(k,enc(o)));self.reseal(c)
  return o
 def approved_bundle(self,k):
  with self.conn() as c:
   c.execute("BEGIN");p,r,a=self.state(c)
   if k not in a:raise ValueError("approval required")
   return bundle(*r[k])
 def export(self,k,path):
  b=self.approved_bundle(k)
  with Path(path).open("xb") as f:f.write(b)
  return {"sha256":sha(b)}
 def verify(self,k,path):
  b=self.approved_bundle(k)
  with Path(path).open("rb") as f:
   if f.read(len(b)+1)!=b:raise ValueError("archive mismatch")
  return {"verified":True,"sha256":sha(b)}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("db");s=p.add_subparsers(dest="cmd",required=True);s.add_parser("init");s.add_parser("list")
 a=s.add_parser("intake");a.add_argument("expected",type=int);a.add_argument("source");a.add_argument("pin");a.add_argument("asof")
 a=s.add_parser("review");a.add_argument("revision",type=int);a.add_argument("asof");a.add_argument("window",type=int)
 a=s.add_parser("approve");a.add_argument("digest")
 for n in ("export","verify"):
  a=s.add_parser(n);a.add_argument("digest");a.add_argument("output")
 x=p.parse_args()
 try:
  d=Studio(x.db)
  if x.cmd=="init":r=d.create()
  elif x.cmd=="list":r=d.list()
  elif x.cmd=="intake":r=d.intake(x.expected,x.source,x.pin,x.asof)
  elif x.cmd=="review":r=d.review(x.revision,x.asof,x.window)
  elif x.cmd=="approve":r=d.approve(x.digest)
  else:r=getattr(d,x.cmd)(x.digest,x.output)
  print(enc(r).decode(),end="")
 except (ValueError,TypeError,KeyError,OSError,sqlite3.Error,ArithmeticError,RecursionError,UnicodeError) as e:p.exit(2,f"Policy Calendar held: {e}\n")
if __name__=="__main__":main()
