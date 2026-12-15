import copy,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as td:
 p=Path(td); b=p/"b";s=p/"s";n=p/"n"
 def write(path,d):path.write_text(json.dumps(d))
 host="demo-endpoint";time="2026-12-15T17:00Z";asof="2026-12-15T17:15Z"
 write(b,dict(schema="endpoint.baseline/v1",host=host,authority="separate-policy-owner",max_minutes=60,expires="2026-12-16T00:00Z"))
 cap=dict(schema="endpoint.capture/v1",host=host,capture="c1",recorded=time)
 def receipt(data):return dict(host=host,capture="c1",recorded=time,data=data)
 cap["defender"]=receipt(dict(AMServiceEnabled=True,AntivirusEnabled=True,RealTimeProtectionEnabled=True,DisableRealtimeMonitoring=False))
 cap["firewall"]=receipt([dict(Name=k,Enabled=True,DefaultInboundAction="Block",PolicyStore="ActiveStore") for k in ("Domain","Private","Public")])
 write(s,cap)
 def run(*args):
  return subprocess.run([sys.executable,"-I","endpoint.py",str(b),str(s),"--baseline-sha256",hashlib.sha256(b.read_bytes()).hexdigest(),"--as-of",asof,*map(str,args)],capture_output=True,text=True)
 assert run().returncode==0
 bad=copy.deepcopy(cap);bad["defender"]["data"]["DisableRealtimeMonitoring"]=True
 bad["firewall"]["data"][2].update(Enabled=False,DefaultInboundAction="Allow");write(s,bad)
 r=run();assert r.returncode==1
 findings={x["control"]:x["status"] for x in json.loads(r.stdout)["initial"]["controls"]}
 assert findings["defender_realtime"]=="conflict" and findings["Public_enabled"]==findings["Public_inbound"]=="fail"
 write(n,cap);assert run("--recheck",n).returncode==2
 cap.update(capture="c2",recorded="2026-12-15T17:13Z")
 for k in ("defender","firewall"):cap[k].update(capture="c2",recorded=cap["recorded"])
 write(n,cap);r=run("--recheck",n);assert r.returncode==0 and len(json.loads(r.stdout)["resolved"])==3
 cap["firewall"]["host"]="unrelated";write(n,cap);r=run("--recheck",n)
 assert r.returncode==1 and sum(x["status"]=="wrong_host" for x in json.loads(r.stdout)["recheck"]["controls"])==6
 print("Exact CLI: nine controls pass; Defender contradiction and public firewall fail; stale replay rejected; fresh same-host evidence resolves 3; foreign evidence held.")
