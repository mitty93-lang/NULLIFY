import hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
ps=os.environ.get("PWSH","pwsh")
def run(*a):return subprocess.run([*map(str,a)],capture_output=True,text=True,timeout=30)
def export(path,*extra):return run(ps,"-NoLogo","-NoProfile","-NonInteractive","-File",root/"Normalize-EndpointExport.ps1","-Asset","demo",*extra,"-Replay",path)
def store(p,data):p.write_text(json.dumps(data))
grammar=run(ps,"-NoLogo","-NoProfile","-Command",'$t=$null;$e=$null;[System.Management.Automation.Language.Parser]::ParseFile($env:NULLIFY_EXPORT,[ref]$t,[ref]$e)>$null;if($e.Count){$e|Out-String;exit 1}')
assert grammar.returncode==0,grammar.stdout+grammar.stderr
with tempfile.TemporaryDirectory() as td:
 p=Path(td);rec=p/"r"; evidence=p/"o"; new=p/"new"; baseline=p/"b"
 t="2026-12-15T17:20Z"
 v=dict(schema="endpoint.windows-replay/v1",host="demo",capture="cap-a",recorded=t,
 defender=dict(recorded=t,status=dict(AMServiceEnabled=True,AntivirusEnabled=True,RealTimeProtectionEnabled=True),preferences=dict(DisableRealtimeMonitoring=True)),
 firewall=dict(recorded=t,policy_store="ActiveStore",profiles=[dict(Name=k,Enabled="False" if k=="Public" else "True",DefaultInboundAction="Allow" if k=="Public" else "Block") for k in ("Domain","Private","Public")]))
 store(rec,v);r=export(rec);assert r.returncode==0,r.stderr
 evidence.write_text(r.stdout);assert json.loads(r.stdout)["firewall"]["data"][2]["Enabled"] is False
 store(baseline,dict(schema="endpoint.baseline/v1",host="demo",authority="separate-policy-owner",max_minutes=60,expires="2026-12-16T00:00Z"))
 pin=hashlib.sha256(baseline.read_bytes()).hexdigest()
 def assess(*a):return run(sys.executable,"-I",root/"endpoint.py",baseline,evidence,"--baseline-sha256",pin,"--as-of","2026-12-15T17:30Z",*a)
 result=assess();assert result.returncode==1
 v["firewall"]["policy_store"]="PersistentStore";store(rec,v);assert export(rec).returncode!=0
 v.update(capture="cap-b",recorded="2026-12-15T17:28Z")
 v["defender"]["preferences"]["DisableRealtimeMonitoring"]=False;v["defender"]["recorded"]=v["recorded"]
 v["firewall"].update(policy_store="ActiveStore",recorded=v["recorded"]);v["firewall"]["profiles"][2].update(Enabled="True",DefaultInboundAction="Block")
 store(rec,v);r=export(rec);assert r.returncode==0,r.stderr
 new.write_text(r.stdout);r=assess("--recheck",new)
 assert r.returncode==0 and len(json.loads(r.stdout)["resolved"])==3
print("Microsoft PowerShell AST parse, replay, active-policy rejection, and exact assessment/recheck passed")
