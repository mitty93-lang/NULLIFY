# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import datetime
from pathlib import Path
def read(p):
 with Path(p).open("rb") as f:b=f.read(1000001)
 if len(b)>1000000:raise ValueError("input too large")
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def label(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}",s):raise ValueError("use opaque ASCII IDs")
 return s
def time(s):
 d=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=s:raise ValueError("noncanonical UTC time")
 return d
def review(p,l):
 if p["schema"]!=1 or l["schema"]!=1 or label(p["case"])!=label(l["case"]):raise ValueError("wrong case/schema")
 at=time(p["as_of"]); evidence={}; state={}; result=[]; events=set()
 for x in p["items"]:
  k=label(x["id"]); digest=x["sha256"]
  if k in evidence or not re.fullmatch("[0-9a-f]{64}",digest):raise ValueError("duplicate item or invalid pin")
  evidence[k]=(digest,label(x["origin"]),label(x["destination"]),time(x["due"]))
 if not evidence:raise ValueError("empty baseline")
 prior=None
 for x in l["events"]:
  k=label(x["item"]);eid=label(x["event_id"]);t=time(x["time"]);actor=label(x["actor"]);kind=x["kind"]
  if eid in events or k not in evidence or t>at or (prior is not None and t<prior):raise ValueError("alien, future, duplicate, or unordered event")
  events.add(eid);prior=t
  if kind not in ("sealed","offered","acknowledged"):raise ValueError("unknown stage")
  pin,src,dest,due=evidence[k];last,issues=state.setdefault(k,([],[]))
  expected=("sealed","offered","acknowledged")
  if len(last)>=3 or kind!=expected[len(last)]:issues.append("stage_order")
  elif issues:issues.append("predecessor_blocked")
  elif actor!=(dest if kind=="acknowledged" else src):issues.append("wrong_role")
  elif x["sha256"]!=pin:issues.append("digest_mismatch")
  else:last.append(kind)
 for k in sorted(evidence):
  _,_,dest,due=evidence[k];last,issues=state.get(k,([],[]))
  if len(last)<3:issues.extend(["awaiting_handoff"]+(["overdue"] if at>due else []))
  result.append(dict(item=k,review_owner=dest,verified_stages=last,findings=sorted(set(issues))))
 return dict(case=p["case"],items=result,decision="hold" if any(x["findings"] for x in result) else "ready")
def main():
 p=argparse.ArgumentParser();p.add_argument("baseline");p.add_argument("timeline");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.baseline),read(a.timeline))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid saved evidence:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return 1 if r["decision"]=="hold" else 0
if __name__=="__main__":sys.exit(main())
