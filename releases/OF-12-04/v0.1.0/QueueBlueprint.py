# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys
from datetime import datetime,timedelta
from pathlib import Path
def load(p):
 with Path(p).open("rb") as s:b=s.read(1500001)
 if len(b)>1500000:raise ValueError("input too large")
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError("duplicate property")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def ident(s):
 if not isinstance(s,str) or not s or s.strip()!=s or len(s)>100 or any(ord(c)<32 for c in s):raise ValueError("invalid opaque label")
 return s
def t(s):
 d=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=s:raise ValueError("noncanonical timestamp")
 return d
def rules(x):
 m={}
 for r in x["rules"]:
  k=(ident(r["category"]),ident(r["severity"]))
  if k in m:raise ValueError("ambiguous exact route")
  minutes=r["response_minutes"]
  if type(minutes)!=int or not 1<=minutes<=1440:raise ValueError("invalid escalation interval")
  m[k]=(ident(r["queue"]),ident(r["escalation"]),minutes)
 if not m:raise ValueError("empty routing policy")
 return m
def review(old,new,cases):
 if any(x["schema"]!=1 for x in (old,new,cases)):raise ValueError("wrong schema")
 if ident(new["previous_version"])!=ident(old["version"]) or ident(new["version"])==old["version"]:raise ValueError("unbound policy version")
 approval=ident(new["change_approval"])
 before,after=rules(old),rules(new);expected={}
 for c in cases["cases"]:
  key=(ident(c["category"]),ident(c["severity"]));case=ident(c["id"])
  if case in expected:raise ValueError("duplicate case ID")
  expected[case]=key
  # Requirements are stated independently of both policies.
  expected_queue=ident(c["expected_queue"]); expected_escalation=ident(c["expected_escalation"]); mins=c["max_response_minutes"]
  if type(mins)!=int or not 1<=mins<=1440:raise ValueError("invalid expected interval")
  expected[case]=(key,t(c["opened"]),expected_queue,expected_escalation,mins)
 result=[]
 def route(m,k,opened):
  if k not in m:return None
  q,e,n=m[k]
  return dict(queue=q,escalation=e,due=(opened+timedelta(minutes=n)).isoformat()+"Z",minutes=n)
 for case,(key,opened,queue,escalation,mins) in sorted(expected.items()):
  prior=route(before,key,opened);current=route(after,key,opened);flags=[]
  if current is None:flags.append("unrouted")
  else:
   if current["queue"]!=queue:flags.append("wrong_queue")
   if current["escalation"]!=escalation:flags.append("wrong_escalation")
   if current["minutes"]>mins:flags.append("late_deadline")
  result.append(dict(case=case,previous=prior,candidate=current,findings=flags))
 changed={k for k in set(before)|set(after) if before.get(k)!=after.get(k)}
 exercised={v[0] for v in expected.values()}
 missing=sorted(changed-exercised)
 return dict(change_approval_reference=approval,from_version=old["version"],candidate_version=new["version"],unexercised_changes=missing,cases=result,decision="hold" if not result or missing or any(v["findings"] for v in result) else "verified")
def main():
 p=argparse.ArgumentParser();p.add_argument("previous");p.add_argument("candidate");p.add_argument("cases");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(load(a.previous),load(a.candidate),load(a.cases))
 except (ValueError,TypeError,KeyError,OSError,AttributeError,OverflowError) as e:print("Invalid saved policy:",e,file=sys.stderr);return 2
 print(json.dumps(r,indent=2,sort_keys=True));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
