# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from pathlib import Path
def read(p):
 with Path(p).open("rb") as f:b=f.read(2000001)
 if len(b)>2000000:raise ValueError("input too large")
 def pairs(it):
  d={}
  for k,v in it:
   if k in d:raise ValueError("duplicate property")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def token(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",s):raise ValueError("invalid opaque ID")
 return s
def decisions(x,known):
 out={}
 for r in x["results"]:
  k=token(r["case"]);o=r["decision"]
  if k not in known or k in out or o not in {"allow","deny","abstain"}:raise ValueError("unknown, duplicate, or invalid observation")
  out[k]=o
 return out
def evaluate(p,b,c):
 if any(x["schema"]!=1 for x in (p,b,c)) or len({token(x["suite"]) for x in (p,b,c)})!=1:raise ValueError("suite mismatch")
 prior=token(b["version"]);current=token(c["version"])
 if (prior,current)!=(p["baseline_version"],p["candidate_version"]) or prior==current:raise ValueError("version mismatch")
 cases={}; stats={}; changes=[]
 for r in p["cases"]:
  k=token(r["id"]);group=token(r["group"]);owner=token(r["owner"]);expect=r["expect"]
  if k in cases or expect not in {"allow","deny"}:raise ValueError("invalid case oracle")
  cases[k]=(group,owner,expect);stats.setdefault(group,dict(total=0,baseline_errors=0,candidate_errors=0,missing=0))
 if not cases:raise ValueError("empty oracle")
 old,new=decisions(b,cases),decisions(c,cases)
 for k,(g,o,want) in sorted(cases.items()):
  q=stats[g];a,z=old.get(k),new.get(k);q["total"]+=1;q["baseline_errors"]+=a!=want;q["candidate_errors"]+=z!=want;q["missing"]+=a is None or z is None
  if a is None or z is None:status="unpaired"
  elif z==want and a!=want:status="improved"
  elif z!=want and a==want:status="regressed"
  elif z!=want:status="persistent_error"
  else:continue
  failure="unexpected_permission" if z=="allow" and want=="deny" else "incorrect_block" if z=="deny" and want=="allow" else "abstention" if z=="abstain" else "missing" if z is None else None
  changes.append(dict(case=k,group=g,owner=o,status=status,candidate_failure=failure))
 hold=any(q["missing"] for q in stats.values()) or any(x["status"]=="regressed" or x["candidate_failure"]=="unexpected_permission" for x in changes)
 return dict(decision="hold" if hold else "pass",baseline=prior,candidate=current,groups=stats,review_queue=changes)
def main():
 p=argparse.ArgumentParser();p.add_argument("oracle");p.add_argument("baseline");p.add_argument("candidate");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=evaluate(read(a.oracle),read(a.baseline),read(a.candidate))
 except (ValueError,KeyError,TypeError,OSError,AttributeError) as e:print("Invalid evaluation:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
