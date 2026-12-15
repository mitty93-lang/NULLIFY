# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,collections,json,re,sys
from pathlib import Path
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):raise ValueError("bad opaque ID")
 return x
def integer(v,a,b):
 if type(v) is not int or not a<=v<=b:raise ValueError("invalid numeric field")
 return v
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def review(x):
 if not isinstance(x,dict) or set(x)!={"as_of","max_age_seconds","suppliers","bulletins"}:raise ValueError("invalid input")
 at=integer(x["as_of"],0,4102444800);age=integer(x["max_age_seconds"],1,31536000)
 if not isinstance(x["suppliers"],dict) or not 1<=len(x["suppliers"])<=10000:raise ValueError("invalid suppliers")
 owners={ident(k):ident(v) for k,v in x["suppliers"].items()}
 items=x["bulletins"]
 if not isinstance(items,list) or not 1<=len(items)<=40000:raise ValueError("invalid bulletin list")
 groups=collections.defaultdict(dict)
 for r in items:
  if not isinstance(r,dict) or set(r)!={"supplier","case","revision","timestamp","status","evidence"}:raise ValueError("invalid record")
  s,k=ident(r["supplier"]),ident(r["case"]);ident(r["evidence"])
  n=integer(r["revision"],1,100000);integer(r["timestamp"],0,at)
  if s not in owners or n in groups[s,k] or r["status"] not in ("open","monitoring","closed"):raise ValueError("unapproved, invalid, or duplicated bulletin")
  groups[s,k][n]=r
 out=[]
 for (s,k),g in sorted(groups.items()):
  revisions=sorted(g);rows=[g[n] for n in revisions]
  if any(a["timestamp"]>b["timestamp"] for a,b in zip(rows,rows[1:])):raise ValueError("nonmonotonic revision time")
  last=rows[-1];flags=[]
  if revisions!=list(range(1,len(revisions)+1)):flags.append("revision_gap")
  if last["status"]!="closed":flags.append("owner_followup")
  if at-last["timestamp"]>age:flags.append("stale_bulletin")
  out.append(dict(supplier=s,case=k,owner=owners[s],revision=revisions[-1],flags=flags))
 return dict(schema="supplier-bulletin/v1",cases=out,held=sum(bool(r["flags"]) for r in out))
def main():
 p=argparse.ArgumentParser(description="Reconcile approved saved supplier status records");p.add_argument("file",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().file.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("input too large")
  o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("SupplierBulletin:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
