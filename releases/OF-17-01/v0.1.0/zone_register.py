# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile offline OT zone classification and operational restrictions."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,s):
 if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque label")
 return x
def uniques(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def rows(xs,s):
 if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid inventory size")
 out={}
 for r in xs:
  fields(r,s);k=ident(r["asset"]);ident(r["zone"])
  if k in out:raise ValueError("duplicate asset")
  g=r["restrictions"]
  if not isinstance(g,list) or len(g)>64:raise ValueError("invalid restrictions")
  h=list(map(ident,g))
  if len(set(h))!=len(h):raise ValueError("duplicate restriction")
  out[k]=(r["zone"],set(h))
 return out
def audit(x):
 fields(x,"approved observed")
 a=rows(x["approved"],"asset zone restrictions")
 b=rows(x["observed"],"asset zone restrictions")
 if not a:raise ValueError("empty approved inventory")
 out=[]
 for k in sorted(a.keys()|b.keys()):
  p,q=a.get(k),b.get(k);miss=[];flags=[]
  if not p:flags.append("unapproved_asset")
  elif not q:flags.append("missing_asset")
  else:
   if p[0]!=q[0]:flags.append("zone_mismatch")
   miss=sorted(p[1]-q[1])
   if miss:flags.append("missing_restriction")
  out.append(dict(asset=k,flags=flags,missing_restrictions=miss))
 return {"schema":"zone-register/v1","assets":out,"held":sum(bool(q["flags"]) for q in out)}
def main():
 p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("data",type=Path)
 print("Created by "+CREDIT,file=sys.stderr)
 try:
  with p.parse_args().data.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  o=audit(json.loads(b.decode(),object_pairs_hook=uniques));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (ValueError,OSError,RecursionError) as e:print("ZoneRegister: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
