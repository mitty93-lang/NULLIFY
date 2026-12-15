# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,collections,json,re,sys
from pathlib import Path
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):raise ValueError("invalid opaque identifier")
 return x
def unique(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def review(x):
 fields(x,"boundaries requirements receipts")
 a=x["boundaries"]
 if not isinstance(a,list) or not 1<=len(a)<=10000:raise ValueError("invalid boundaries")
 boundaries=set(map(label,a))
 if len(boundaries)!=len(a):raise ValueError("duplicate boundary")
 if not isinstance(x["requirements"],list) or not 1<=len(x["requirements"])<=20000:raise ValueError("invalid requirement count")
 scope={}
 for r in x["requirements"]:
  fields(r,"boundary control min_passes")
  k=label(r["boundary"]),label(r["control"]);n=r["min_passes"]
  if k in scope or k[0] not in boundaries or type(n) is not int or not 1<=n<=100:raise ValueError("invalid scope")
  scope[k]=n
 if not isinstance(x["receipts"],list) or len(x["receipts"])>50000:raise ValueError("invalid receipt count")
 seen=set();counts=collections.Counter();failed=set()
 for r in x["receipts"]:
  fields(r,"boundary control receipt verdict")
  k=label(r["boundary"]),label(r["control"])
  i=label(r["receipt"]);v=r["verdict"]
  if k not in scope or i in seen or v not in ("pass","fail"):raise ValueError("unapproved or repeated acceptance evidence")
  seen.add(i)
  if v=="pass":counts[k]+=1
  else:failed.add(k)
 rows=[dict(boundary=k[0],control=k[1],passes=counts[k],required=n,
    status="failed_evidence" if k in failed else "missing_passes" if counts[k]<n else "accepted") for k,n in sorted(scope.items())]
 unscoped=sorted(boundaries-{k[0] for k in scope})
 return dict(schema="control-trace/v1",reviews=rows,unscoped_boundaries=unscoped,held=sum(r["status"]!="accepted" for r in rows)+len(unscoped))
def main():
 p=argparse.ArgumentParser(description="Reconcile design acceptance receipts");p.add_argument("design",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().design.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("ControlTrace:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
