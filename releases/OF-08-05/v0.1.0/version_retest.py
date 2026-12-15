# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from pathlib import Path
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque identifier")
 return x
def integer(n):
 if type(n) is not int or not 0<=n<=4102444800:raise ValueError("invalid UTC timestamp")
 return n
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def records(xs,s):
 if not isinstance(xs,list) or len(xs)>25000:raise ValueError("invalid record count")
 d={}
 for x in xs:
  fields(x,s); k=ident(x["build"]),ident(x["control"])
  if k in d:raise ValueError("duplicate build/control")
  d[k]=x
 return d
def review(x):
 fields(x,"as_of scope retests");at=integer(x["as_of"])
 scope=records(x["scope"],"build control remediated_at")
 retests=records(x["retests"],"build control tested_at result evidence")
 if not scope or retests.keys()-scope.keys():raise ValueError("empty scope or unapproved retest")
 out=[]
 for (b,c),s in sorted(scope.items()):
  after=integer(s["remediated_at"])
  if after>at:raise ValueError("future remediation")
  r=retests.get((b,c))
  if not r:state="missing_retest"
  else:
   time=integer(r["tested_at"]);ident(r["evidence"])
   if time>at or r["result"] not in ("pass","fail"):raise ValueError("invalid retest time or result")
   state="stale_retest" if time<after else "failed_retest" if r["result"]=="fail" else "accepted"
  out.append(dict(build=b,control=c,state=state))
 return dict(schema="version-retest/v1",reviews=out,held=sum(r["state"]!="accepted" for r in out))
def main():
 p=argparse.ArgumentParser(description="Reconcile exact mobile-build retest evidence");p.add_argument("assessment",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().assessment.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("VersionRetest:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
