import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 p=Path(d);b=p/"p";s=p/"s";n=p/"n"
 def put(p,x):p.write_text(json.dumps(x));return hashlib.sha256(p.read_bytes()).hexdigest()
 def row(day,start,end):return dict(day=day,start=start,end=end)
 policy=dict(schema="nullify.family.policy/v1",clock="home-local",profiles={"profile-a":[row("sun","23:00","01:00"),row("mon","00:30","01:15")]})
 pin=put(b,policy)
 good=dict(schema="nullify.family.snapshot/v1",clock="home-local",profiles={"profile-a":[row("sun","23:00","24:00"),row("mon","00:00","01:15")]})
 def run(x,*a):
  put(s,x);return subprocess.run([sys.executable,"-I",str(root/"schedule_guard.py"),str(b),str(s),"--sha256",pin,*map(str,a)],capture_output=True,text=True)
 assert run(good).returncode==0
 bad=dict(good,profiles={"profile-a":[row("sun","23:30","02:00")]})
 r=run(bad);x=json.loads(r.stdout)["initial"]["profiles"][0]
 assert r.returncode==1 and x["extra_minutes"]==45 and x["missing_minutes"]==30 and x["extra_windows"]==[row("mon","01:15","02:00")]
 put(n,good);assert run(bad,"--recheck",n).returncode==0
 assert run(good,"--recheck",n).returncode==2 and run(dict(good,clock="foreign")).returncode==2
 assert run(dict(good,profiles={"profile-b":[]})).returncode==1
 print("Midnight/week wrap and interval union passed; excessive/missing minutes exact; corrected schedule passed; foreign/repeated/missing scope held")
