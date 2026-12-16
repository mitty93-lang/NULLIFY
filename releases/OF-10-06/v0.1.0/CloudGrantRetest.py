# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from pathlib import Path
from datetime import datetime
def read(p):
 with Path(p).open("rb") as f:b=f.read(1500001)
 if len(b)>1500000:raise ValueError("input too large")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def key(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",x):raise ValueError("invalid opaque ID")
 return x
def utc(s):
 d=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=s:raise ValueError("invalid UTC time")
 return d
def grants(rows):
 if not isinstance(rows,list):raise ValueError("expected list")
 g=set()
 for r in rows:
  k=tuple(key(r[z]) for z in ("principal","resource","role"))
  if k in g:raise ValueError("duplicate grant")
  g.add(k)
 return g
def review(plan,before,after):
 if any(x["schema"]!=1 for x in (plan,before,after)) or len({key(x["scope"]) for x in (plan,before,after)})!=1:raise ValueError("scope/schema mismatch")
 if (key(before["revision"]),key(after["revision"]))!=(key(plan["from_revision"]),key(plan["to_revision"])) or before["revision"]==after["revision"]:raise ValueError("revision binding mismatch")
 if not utc(before["observed"])<utc(plan["approved"])<=utc(plan["applied"])<utc(after["observed"]):raise ValueError("invalid change chronology")
 operator=key(plan["operator"]);reviewer=key(after["reviewer"])
 if reviewer==operator:raise ValueError("operator cannot supply independent retest")
 if before["complete"] is not True or after["complete"] is not True:return dict(decision="hold",reason="incomplete_scope",changes=[])
 old,new=grants(before["grants"]),grants(after["grants"])
 remove,add=grants(plan["revoke"]),grants(plan["add"])
 if not remove or not remove<=old or old&add or remove&add:raise ValueError("incoherent approved remediation")
 expected=(old-remove)|add
 owners={key(k):key(v) for k,v in plan["owners"].items()}
 rows=[]
 for k in sorted(old|new|add):
  if k in expected and k not in new:state="approved_addition_missing" if k in add else "required_grant_lost"
  elif k in new and k not in expected:state="revocation_not_observed" if k in remove else "unapproved_new_grant"
  elif k in remove:state="revoked"
  elif k in add:state="authorized_addition"
  else:continue
  owner=owners.get(k[0])
  if owner is None:raise ValueError("missing remediation owner")
  rows.append(dict(principal=k[0],resource=k[1],role=k[2],owner=owner,state=state))
 return dict(decision="hold" if new!=expected else "verified",changes=rows)
def main():
 p=argparse.ArgumentParser();p.add_argument("plan");p.add_argument("before");p.add_argument("after");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.plan),read(a.before),read(a.after))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid evidence:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
