# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Check declared isolation invariants without network interaction."""
import argparse,collections,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,s):
 if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}",x):raise ValueError("invalid opaque label")
 return x
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def check(x):
 fields(x,"classes edges requirements")
 if not isinstance(x["classes"],list) or not 2<=len(x["classes"])<=256:raise ValueError("invalid class count")
 known=set(map(label,x["classes"]))
 if len(known)!=len(x["classes"]):raise ValueError("duplicate class")
 adj=collections.defaultdict(set)
 if not isinstance(x["edges"],list) or len(x["edges"])>8192:raise ValueError("invalid edge count")
 for row in x["edges"]:
  if not isinstance(row,list) or len(row)!=2:raise ValueError("invalid edge")
  a,b=map(label,row)
  if a not in known or b not in known or a==b or b in adj[a]:raise ValueError("unknown or repeated edge")
  adj[a].add(b)
 if not isinstance(x["requirements"],list) or not 1<=len(x["requirements"])<=4096:raise ValueError("invalid requirement count")
 cache={};ids=set();out=[]
 for r in x["requirements"]:
  fields(r,"id from to reachable")
  i,a,b=map(label,(r["id"],r["from"],r["to"]))
  if i in ids or a not in known or b not in known or a==b or type(r["reachable"]) is not bool:raise ValueError("invalid requirement")
  ids.add(i)
  if a not in cache:
   seen={a};q=collections.deque([a])
   while q:
    for n in adj[q.popleft()]:
     if n not in seen:seen.add(n);q.append(n)
   cache[a]=seen
  actual=b in cache[a]
  out.append(dict(check=i,state="pass" if actual==r["reachable"] else "isolation_failure" if actual else "approved_access_missing"))
 return {"schema":"plane-separation/v1","checks":sorted(out,key=lambda r:r["check"]),"held":sum(r["state"]!="pass" for r in out)}
def main():
 p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("design",type=Path)
 print("Created by "+CREDIT,file=sys.stderr)
 try:
  with p.parse_args().design.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("input too large")
  o=check(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("PlaneSeparation: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
