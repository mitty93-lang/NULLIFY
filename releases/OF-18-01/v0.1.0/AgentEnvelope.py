# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys,re
from pathlib import Path
def data(p):
 with Path(p).open("rb") as r:b=r.read(1500001)
 if len(b)>1500000:raise ValueError("input exceeds size limit")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r"[a-zA-Z0-9_.:/-]{1,100}",s):raise ValueError("expected opaque identifier (no wildcards)")
 return s
def rules(rows):
 out={}
 if not isinstance(rows,list):raise ValueError("rules must be a list")
 for r in rows:
  k=tuple(ident(r[i]) for i in ("tool","action","resource"))
  if not isinstance(r["approval"],bool) or k in out:raise ValueError("invalid approval or duplicate route")
  out[k]=r["approval"]
 return out
def inventory(x):
 out={}
 if not isinstance(x,list):raise ValueError("inventory must be a list")
 for r in x:
  k=ident(r["agent"])
  if k in out:raise ValueError("duplicate agent")
  out[k]=(ident(r["owner"]),rules(r["routes"]))
 return out
def review(p,x):
 if p["schema"]!=1 or x["schema"]!=1 or ident(p["deployment"])!=ident(x["deployment"]):raise ValueError("wrong deployment")
 approved=inventory(p["agents"]); observed=inventory(x["agents"])
 if not approved or not observed:raise ValueError("missing approved or observed inventory")
 result=[]
 for k in sorted(set(approved)|set(observed)):
  expect=approved.get(k);actual=observed.get(k);flags=[];changes=[]
  if expect is None:flags.append("undeclared_agent")
  elif actual is None:flags.append("missing_observed_agent")
  else:
   if expect[0]!=actual[0]:flags.append("owner_mismatch")
   for route in sorted(set(expect[1])|set(actual[1])):
    if route not in expect[1]: status="unapproved_route"
    elif route not in actual[1]:status="missing_route"
    elif expect[1][route] and not actual[1][route]:status="approval_weakened"
    elif not expect[1][route] and actual[1][route]:status="approval_strengthened"
    else:continue
    changes.append(dict(tool=route[0],action=route[1],resource=route[2],finding=status))
  result.append(dict(agent=k,review_owner=expect[0] if expect else actual[0],findings=flags,routes=changes))
 return dict(agents=result,held=sum(bool(y["findings"] or any(z["finding"]!="approval_strengthened" for z in y["routes"])) for y in result))
def main():
 p=argparse.ArgumentParser();p.add_argument("approved");p.add_argument("observed");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(data(a.approved),data(a.observed))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid saved inventory:",e,file=sys.stderr);return 2
 print(json.dumps(r,indent=2,sort_keys=True));return int(bool(r["held"]))
if __name__=="__main__":sys.exit(main())
