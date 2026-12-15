# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,calendar,datetime,json,re,sys
from pathlib import Path
def fields(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
 return x
def date(x):
 if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("invalid date")
 return datetime.date.fromisoformat(x)
def next_date(d,n):
 y,m=divmod(d.year*12+d.month-1+n,12)
 return datetime.date(y,m+1,min(d.day,calendar.monthrange(y,m+1)[1]))
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def records(xs,s):
 if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid records")
 d={}
 for r in xs:
  fields(r,s);k=ident(r["policy"])
  if k in d:raise ValueError("duplicate policy")
  d[k]=r
 return d
def audit(x):
 fields(x,"as_of policies approvals");at=date(x["as_of"])
 plan=records(x["policies"],"policy owner revision cadence_months")
 approvals=records(x["approvals"],"policy revision approver approved_on evidence")
 if not plan or approvals.keys()-plan.keys():raise ValueError("missing or out-of-scope policies")
 out=[]
 for k,v in sorted(plan.items()):
  a=approvals.get(k);owner=ident(v["owner"]);rev=ident(v["revision"]);n=v["cadence_months"];due=None
  if type(n) is not int or not 1<=n<=120:raise ValueError("invalid cadence")
  if not a:state="missing_approval"
  else:
   signed=date(a["approved_on"]);ident(a["evidence"])
   if signed>at:raise ValueError("future approval")
   approver=ident(a["approver"])
   if ident(a["revision"])!=rev:state="stale_revision"
   elif approver.casefold()==owner.casefold():state="no_independent_approval"
   else:
    due=next_date(signed,n)
    state="overdue" if due<at else "due_today" if due==at else "current"
  out.append(dict(policy=k,owner=owner,due=due.isoformat() if due else None,state=state))
 return dict(schema="policy-cadence/v1",schedule=out,held=sum(r["state"] not in ("due_today","current") for r in out))
def main():
 p=argparse.ArgumentParser(description="Calculate security policy governance review dates");p.add_argument("governance",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().governance.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  o=audit(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (ValueError,OSError,RecursionError,OverflowError) as e:print("PolicyCadence:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
