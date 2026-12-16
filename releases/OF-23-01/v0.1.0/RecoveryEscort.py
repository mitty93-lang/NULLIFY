# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from pathlib import Path
from datetime import datetime
def read(p):
 with Path(p).open("rb") as s:b=s.read(1000001)
 if len(b)>1000000:raise ValueError("input size exceeded")
 def pairs(it):
  d={}
  for k,v in it:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def ref(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",s):raise ValueError("use opaque identifiers")
 return s
def utc(s):
 d=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=s:raise ValueError("invalid UTC timestamp")
 return d
def reconcile(plan,ledger):
 if plan["schema"]!=1 or ledger["schema"]!=1 or ref(plan["case"])!=ref(ledger["case"]):raise ValueError("case/schema mismatch")
 now=utc(plan["as_of"]); approved={}
 for r in plan["accounts"]:
  k=ref(r["id"]); provider=ref(r["provider_route"]); owner=ref(r["owner_route"])
  if k in approved or provider==owner:raise ValueError("duplicate account or identical routes")
  approved[k]=(provider,owner,utc(r["due"]))
 if not approved:raise ValueError("no recovery accounts")
 state={k:("awaiting_provider",None,None) for k in approved}
 stage={("awaiting_provider","request_logged"):"awaiting_provider_result",("awaiting_provider_result","provider_confirmed"):"awaiting_owner_check",("awaiting_provider_result","provider_blocked"):"provider_blocked",("provider_blocked","request_logged"):"awaiting_provider_result",("awaiting_owner_check","owner_verified"):"restored",("awaiting_owner_check","owner_failed"):"provider_blocked",("restored","owner_failed"):"provider_blocked"}
 events=set()
 for e in ledger["events"]:
  k=ref(e["account"]); eid=ref(e["reference"]);stamp=utc(e["time"]);kind=e["event"]
  if k not in approved or eid in events or stamp>now:raise ValueError("outside scope, duplicate reference, or future event")
  events.add(eid); prior,last,active=state[k]
  if last is not None and stamp<=last:raise ValueError("non-increasing account event timestamps")
  p,o,_=approved[k];expected=o if kind in {"request_logged","owner_verified","owner_failed"} else p
  if ref(e["route"])!=expected:raise ValueError("wrong independent evidence route")
  nxt=stage.get((prior,kind));ticket=ref(e["ticket"])
  if nxt is None or (kind!="request_logged" and ticket!=active):raise ValueError("invalid transition or provider ticket mismatch")
  if kind=="request_logged" and active==ticket:raise ValueError("retry must reference a fresh provider ticket")
  state[k]=(nxt,stamp,ticket)
 rows=[]
 for k,(p,o,due) in sorted(approved.items()):
  s,_,_=state[k];route=o if s in {"awaiting_provider","awaiting_owner_check","provider_blocked"} else p if s=="awaiting_provider_result" else None
  rows.append(dict(account=k,state=s,next_route=route,overdue=route is not None and due<now))
 return dict(case=plan["case"],accounts=rows,decision="restored" if all(r["state"]=="restored" for r in rows) else "follow_up")
def main():
 p=argparse.ArgumentParser();p.add_argument("plan");p.add_argument("ledger");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=reconcile(read(a.plan),read(a.ledger))
 except (ValueError,KeyError,TypeError,OSError,AttributeError) as e:print("Invalid recovery records:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]!="restored")
if __name__=="__main__":sys.exit(main())
