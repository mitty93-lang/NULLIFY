# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from pathlib import Path
def fields(x,s):
 if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):raise ValueError("invalid opaque label")
 return x
def integer(x,a,b):
 if type(x) is not int or not a<=x<=b:raise ValueError("numeric field outside bounds")
 return x
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def plan(x):
 fields(x,"capacity controls");cap=integer(x["capacity"],1,200)
 if not isinstance(x["controls"],list) or not 1<=len(x["controls"])<=5000:raise ValueError("invalid count")
 entries={}
 for r in x["controls"]:
  fields(r,"id current target depends");k=ident(r["id"])
  current=integer(r["current"],0,5);target=integer(r["target"],0,5)
  if k in entries or not isinstance(r["depends"],list) or len(r["depends"])>128:raise ValueError("duplicate control or bad prerequisite list")
  names=set(map(ident,r["depends"]))
  if len(names)!=len(r["depends"]) or k in names:raise ValueError("duplicate or self prerequisite")
  entries[k]=(current,target,names)
 for k,(_,_,p) in entries.items():
  if p-entries.keys():raise ValueError("undeclared prerequisite")
 done={k for k,(a,b,_) in entries.items() if a>=b}
 pending=entries.keys()-done;out=[];wave=0
 while pending:
  ready=sorted(k for k in pending if entries[k][2]<=done)
  if not ready:raise ValueError("cycle among unresolved improvements")
  chosen=ready[:cap];wave+=1
  out.append(dict(wave=wave,controls=[dict(id=k,gap=entries[k][1]-entries[k][0]) for k in chosen]))
  done.update(chosen);pending.difference_update(chosen)
 return dict(schema="maturity-steps/v1",waves=out)
def main():
 p=argparse.ArgumentParser(description="Sequence authorized improvements");p.add_argument("plan",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().plan.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  print(json.dumps(plan(json.loads(b.decode(),object_pairs_hook=unique)),indent=2));return 0
 except (ValueError,OSError,RecursionError) as e:print("MaturitySteps:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
