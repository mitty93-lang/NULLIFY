# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Calculate staffing coverage and exact control-role handover gaps from saved receipts."""
import argparse,collections,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,s):
 if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
 return x
def minute(x):
 if type(x) is not int or not 0<=x<=5256000:raise ValueError("invalid minute")
 return x
def span(x):
 a,b=minute(x["start"]),minute(x["end"])
 if not a<b:raise ValueError("empty or reversed interval")
 return a,b
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def review(x):
 fields(x,"requirements staffing")
 if not isinstance(x["requirements"],list) or not 1<=len(x["requirements"])<=5000:raise ValueError("invalid requirements")
 if not isinstance(x["staffing"],list) or len(x["staffing"])>50000:raise ValueError("invalid receipts")
 scope={}
 for r in x["requirements"]:
  fields(r,"role start end");k=ident(r["role"])
  if k in scope:raise ValueError("duplicate role")
  scope[k]=span(r)
 grouped=collections.defaultdict(list);seen=set()
 for r in x["staffing"]:
  fields(r,"role start end receipt");k=ident(r["role"]);rid=ident(r["receipt"]);a,b=span(r)
  if k not in scope or (k,rid) in seen:raise ValueError("unknown role or duplicate receipt")
  seen.add((k,rid));l,h=scope[k];a,b=max(a,l),min(b,h)
  if a<b:grouped[k].append((a,b))
 reports=[]
 for k,(a,b) in sorted(scope.items()):
  cursor=a; gaps=[]
  for low,high in sorted(grouped[k]):
   if low>cursor:gaps.append([cursor,low])
   cursor=max(cursor,high)
  if cursor<b:gaps.append([cursor,b])
  missed=sum(high-low for low,high in gaps)
  reports.append(dict(role=k,covered_minutes=b-a-missed,uncovered_minutes=missed,gaps=gaps))
 return {"schema":"duty-coverage/v1","roles":reports,"held":sum(bool(r["gaps"]) for r in reports)}
def main():
 p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
 print("Created by "+CREDIT,file=sys.stderr)
 try:
  with p.parse_args().review.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("input too large")
  o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("DutyCoverage: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
