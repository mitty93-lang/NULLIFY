# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from pathlib import Path
def load(p):
 with Path(p).open("rb") as f:b=f.read(1000001)
 if len(b)>1000000:raise ValueError("input too large")
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError("duplicate property")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",x):raise ValueError("invalid reference")
 return x
def evaluate(p,e):
 if p["schema"]!=1 or e["schema"]!=1 or ident(p["release"])!=ident(e["release"]):raise ValueError("wrong schema or release")
 checks={};seen=set();rows=[]
 for r in p["checks"]:
  k=ident(r["id"]); required=r["minimum"]
  if k in checks or type(required)!=int or not 1<=required<=10:raise ValueError("duplicate check or invalid minimum")
  checks[k]=(ident(r["producer"]),ident(r["method"]),required,{},0)
 if not checks:raise ValueError("empty methodology")
 for r in e["results"]:
  k=ident(r["check"]);ref=ident(r["reference"]);who=ident(r["reviewer"]);method=ident(r["method"]);outcome=r["outcome"]
  if k not in checks or ref in seen or outcome not in {"pass","fail","not_run"}:raise ValueError("unknown check, duplicate reference, or invalid outcome")
  seen.add(ref); producer,expected,minimum,valid,excluded=checks[k]
  if who==producer or method!=expected:
   checks[k]=(producer,expected,minimum,valid,excluded+1);continue
  if who in valid:raise ValueError("duplicate independent reviewer")
  valid[who]=outcome
 for k,(_,method,minimum,valid,excluded) in sorted(checks.items()):
  passes=sum(x=="pass" for x in valid.values());fails=sum(x=="fail" for x in valid.values())
  status=("conflict" if passes else "failed") if fails else "verified" if passes>=minimum else "insufficient"
  rows.append(dict(check=k,method=method,status=status,required=minimum,passes=passes,failures=fails,excluded=excluded))
 return dict(release=p["release"],checks=rows,decision="verified" if all(x["status"]=="verified" for x in rows) else "hold")
def main():
 p=argparse.ArgumentParser();p.add_argument("methodology");p.add_argument("evidence");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=evaluate(load(a.methodology),load(a.evidence))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid evaluation:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
