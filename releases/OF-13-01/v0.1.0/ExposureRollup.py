# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def read(p):
 with Path(p).open("rb") as f:b=f.read(2000001)
 if len(b)>2000000:raise ValueError("input exceeds size limit")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise ValueError("duplicate property")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def token(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",x):raise ValueError("invalid opaque label")
 return x
def day(s):
 d=date.fromisoformat(s)
 if d.isoformat()!=s:raise ValueError("noncanonical date")
 return d
def snapshot(x,inventory):
 d=day(x["date"]); by={}
 for r in x["assets"]:
  a=token(r["asset"])
  if a in by or a not in inventory:raise ValueError("duplicate or unapproved asset")
  if r["coverage"] not in {"complete","failed"}:raise ValueError("unknown coverage")
  entries={}
  for q in r["findings"]:
   k=token(q["id"]);sev=q["severity"]
   if k in entries or sev not in {"low","moderate","high","critical"}:raise ValueError("duplicate finding or invalid severity")
   entries[k]=sev
  if r["coverage"]=="failed" and entries:raise ValueError("failed observation cannot claim findings")
  by[a]=(r["coverage"],entries)
 return d,by
def review(p,a,b):
 if any(x["schema"]!=1 for x in (p,a,b)) or len({token(x["scope"]) for x in (p,a,b)})!=1:raise ValueError("wrong scope/schema")
 inv={token(k):token(v) for k,v in p["asset_owners"].items()}
 if not inv:raise ValueError("empty scope")
 da,old=snapshot(a,inv);db,new=snapshot(b,inv)
 if da>=db:raise ValueError("reports not in chronological order")
 rows=[];gaps=[]
 for asset,owner in sorted(inv.items()):
  was,prev=old.get(asset,("missing",{}));now,current=new.get(asset,("missing",{}))
  if now!="complete":gaps.append(dict(asset=asset,owner=owner,coverage=now))
  for k in sorted(set(prev)|set(current)):
   if k in current and k in prev:state="persisting"
   elif k in current:state="new" if was=="complete" else "first_observed"
   else:state="not_observed" if now=="complete" else "coverage_gap"
   rows.append(dict(asset=asset,owner=owner,finding=k,prior_severity=prev.get(k),current_severity=current.get(k),state=state))
 return dict(previous=da.isoformat(),current=db.isoformat(),rows=rows,coverage_gaps=gaps,complete_assets=len(inv)-len(gaps))
def main():
 p=argparse.ArgumentParser();p.add_argument("scope");p.add_argument("previous");p.add_argument("current");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.scope),read(a.previous),read(a.current))
 except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:print("Invalid report:",e,file=sys.stderr);return 2
 print(json.dumps(r,indent=2,sort_keys=True));return int(bool(r["coverage_gaps"]))
if __name__=="__main__":sys.exit(main())
