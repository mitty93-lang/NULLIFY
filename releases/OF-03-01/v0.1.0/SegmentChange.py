# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import datetime
from pathlib import Path
def read(p):
 with Path(p).open("rb") as f:b=f.read(1500001)
 if len(b)>1500000:raise ValueError("input exceeds size limit")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def key(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,120}",x):raise ValueError("invalid reference")
 return x
def utc(x):
 d=datetime.strptime(x,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=x:raise ValueError("not canonical UTC")
 return d
def review(p,l):
 if p["schema"]!=1 or l["schema"]!=1 or key(p["change"])!=key(l["change"]):raise ValueError("change/schema mismatch")
 utc_min=utc(p["window_start"]);utc_max=utc(p["window_end"]);asof=utc(l["as_of"])
 if not utc_min<utc_max or asof<utc_min:raise ValueError("invalid change window")
 owner=key(p["owner"]); reviewer=key(p["reviewer"])
 if owner==reviewer:raise ValueError("separate operator and reviewer required")
 expected={}
 for c in p["checks"]:
  k=key(c["id"])
  if k in expected or c["expect"] not in {"healthy","isolated"}:raise ValueError("invalid check plan")
  expected[k]=c["expect"]
 if not expected or set(expected.values())!={"healthy","isolated"}:raise ValueError("plan needs both availability and isolation controls")
 changes=[]
 for e in l["changes"]:
  d=utc(e["time"]);action=e["event"];rev=key(e["revision"])
  if d>asof or (changes and d<=changes[-1][0]) or action not in {"applied","rolled_back"}:raise ValueError("invalid change history")
  if rev!=key(p["candidate" if action=="applied" else "baseline"]):raise ValueError("revision mismatch")
  if not changes and action!="applied" or changes and action==changes[-1][1]:raise ValueError("invalid revision transition")
  changes.append((d,action,rev))
 flags=[]
 if not changes:flags.append("no_applied_change")
 if any(not utc_min<=x[0]<=utc_max for x in changes):flags.append("outside_change_window")
 if changes and changes[-1][1]=="rolled_back":flags.append("rollback_review_required")
 latest={}
 for e in l["observations"]:
  d=utc(e["time"]);k=key(e["check"]);rev=key(e["revision"]);actor=key(e["reviewer"]);result=e["result"]
  if d>asof or k not in expected or result not in {"healthy","isolated","failed"}:raise ValueError("invalid observation")
  if not changes or d<=changes[-1][0] or rev!=changes[-1][2] or actor!=reviewer:continue
  if k in latest and d==latest[k][0]:raise ValueError("ambiguous observation")
  if k not in latest or d>latest[k][0]:latest[k]=(d,result)
 rows=[dict(id=k,expected=v,observed=latest[k][1] if k in latest else None) for k,v in sorted(expected.items())]
 return dict(change=p["change"],owner=owner,flags=flags,checks=rows,decision="verified" if not flags and all(r["expected"]==r["observed"] for r in rows) else "hold")
def main():
 p=argparse.ArgumentParser();p.add_argument("approved");p.add_argument("observed");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.approved),read(a.observed))
 except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:print("Invalid change evidence:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
