import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
 p=Path(d); b=p/"b"; c=p/"c"; l=p/"l"; tm="2026-12-15T17:40Z"
 def put(p,x):p.write_text(json.dumps(x))
 def body(data):return dict(host="win",capture="c1",recorded=tm,data=data)
 put(b,dict(schema="endpoint.baseline/v1",host="win",authority="owner",max_minutes=60,expires="2026-12-16T00:00Z"))
 a=dict(schema="endpoint.capture/v1",host="win",capture="c1",recorded=tm,defender=body(dict(AMServiceEnabled=True,AntivirusEnabled=True,RealTimeProtectionEnabled=True,DisableRealtimeMonitoring=False)),firewall=body([dict(Name=x,Enabled=True,DefaultInboundAction="Block",PolicyStore="ActiveStore") for x in ("Domain","Private","Public")]))
 put(c,a)
 def view(store,recorded,action):
  return dict(store=store,recorded=recorded,profiles=[dict(Name="Public",Enabled=True,DefaultInboundAction=action)])
 v=dict(schema="endpoint.firewall.layers/v1",host="win",capture="c1",views=[view("RSOP",tm,"Allow"),view("PersistentStore","2026-12-15T17:24Z","NotConfigured")])
 def run():
  put(l,v);return subprocess.run([sys.executable,"-I","firewall_layers.py",str(b),str(c),str(l),"--baseline-sha256",hashlib.sha256(b.read_bytes()).hexdigest(),"--as-of","2026-12-15T17:45Z"],capture_output=True,text=True)
 r=run();assert r.returncode==0 and [x["status"] for x in json.loads(r.stdout)["advisory"]]==["layer_differs","unbound_time"],r
 a["firewall"]["data"][2]["DefaultInboundAction"]="NotConfigured";put(c,a)
 r=run();assert r.returncode==1 and json.loads(r.stdout)["advisory"][0]["status"]=="effective_unknown"
 v["views"][0]["profiles"][0]["DefaultInboundAction"]="Invalid";assert run().returncode==2
 v["host"]="wrong";assert run().returncode==2
 print("RSOP conflicts and stale layers kept separate; unknown effective policy did not pass; malformed and foreign layers rejected")
