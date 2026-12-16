# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys
from datetime import date
from pathlib import Path
def load(p):
 with Path(p).open("rb") as f: b=f.read(2000001)
 if len(b)>2000000: raise ValueError("file too large")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d: raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def day(s):
 d=date.fromisoformat(s)
 if d.isoformat()!=s: raise ValueError("invalid date")
 return d
def label(s):
 if not isinstance(s,str) or not s or len(s)>160 or s!=s.strip() or any(ord(x)<32 for x in s): raise ValueError("invalid label")
 return s
def review(plan,register,asof):
 if plan["schema"]!=1 or register["schema"]!=1: raise ValueError("incorrect schema")
 owners={label(k):label(v) for k,v in plan["owners"].items()}
 out=[];seen=set()
 for c in register["cases"]:
  key=label(c["id"]); team=label(c["route"])
  if key in seen or team not in owners: raise ValueError("duplicate case or unknown route")
  seen.add(key); opened=day(c["opened"]); due=day(c["review_due"])
  if not opened<=min(asof,due): raise ValueError("inconsistent open/due dates")
  events=c["events"]; stage="open"; prev=opened; flags=[]
  for e in events:
   dt=day(e["date"]); kind=e["kind"];label(e["ref"])
   if not prev<=dt<=asof: raise ValueError("event date out of order")
   nxt={("open","reviewed"):"reviewed",("reviewed","request_recorded"):"pending",("pending","resolution_verified"):"resolved",("reviewed","closed_no_action"):"closed_no_action",("resolved","reopened"):"open",("closed_no_action","reopened"):"open"}.get((stage,kind))
   if nxt is None: raise ValueError("invalid lifecycle transition")
   stage=nxt;prev=dt
  if stage in {"pending","reviewed","open"}:
   if due<asof: flags.append("overdue")
   flags.append({"open":"review_evidence","reviewed":"record_decision","pending":"verify_outcome"}[stage])
  out.append(dict(case_id=key,owner=owners[team],status=stage,days_overdue=(asof-due).days if "overdue" in flags else 0,actions=flags))
 out.sort(key=lambda x:(-x["days_overdue"],x["case_id"]))
 return dict(cases=out,open=sum(bool(x["actions"]) for x in out),overdue=sum(x["days_overdue"]>0 for x in out))
def main():
 p=argparse.ArgumentParser();p.add_argument("routing");p.add_argument("register");p.add_argument("--as-of",required=True)
 a=p.parse_args();print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try: r=review(load(a.routing),load(a.register),day(a.as_of))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e: print("Invalid case register:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2))
 return 1 if r["open"] else 0
if __name__=="__main__":sys.exit(main())
