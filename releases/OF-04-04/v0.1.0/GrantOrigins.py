# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def read(p):
 with Path(p).open("rb") as r:b=r.read(2000001)
 if len(b)>2000000:raise ValueError("input too large")
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def key(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:/-]{1,160}",s):raise ValueError("invalid opaque identifier")
 return s
def day(s):
 x=date.fromisoformat(s)
 if x.isoformat()!=s:raise ValueError("invalid date")
 return x
def names(ls):
 if not isinstance(ls,list):raise ValueError("expected list")
 a=set(map(key,ls))
 if len(a)!=len(ls):raise ValueError("duplicate list value")
 return a
def review(p,x):
 if p["schema"]!=1 or x["schema"]!=1 or key(p["export"])!=key(x["export"]):raise ValueError("export pin mismatch")
 now=day(p["as_of"]); stale=p["stale_days"]
 if type(stale) is not int or not 1<=stale<=730:raise ValueError("invalid stale window")
 granted={key(k):names(v) for k,v in x["groups"].items()}
 allowed={key(k):names(v) for k,v in p["allow"].items()}
 out=[];seen=set(); budget=0
 for a in x["accounts"]:
  who=key(a["id"]);owner=key(a["owner"]); memberships=names(a["groups"]);direct=names(a["direct"])
  if who in seen or not memberships<=granted.keys():raise ValueError("duplicate account or unknown group")
  seen.add(who)
  origins={k:{"direct"} for k in direct}
  budget+=len(direct)
  for g in memberships:
   budget+=len(granted[g])
   if budget>100000:raise ValueError("grant expansion exceeds limit")
   for k in granted[g]:origins.setdefault(k,set()).add("group:"+g)
  last=day(a["last_use"]) if a["last_use"] is not None else None
  if last and last>now:raise ValueError("future account-use evidence")
  findings=[]
  if who not in allowed:findings.append("missing_baseline")
  if last is None:findings.append("missing_last_use")
  elif (now-last).days>stale:findings.append("stale_account")
  excess=sorted(set(origins)-allowed[who]) if who in allowed else None
  if excess:findings.append("excess_permissions")
  out.append(dict(account=who,owner=owner,findings=findings,excess=excess,origins={k:sorted(v) for k,v in sorted(origins.items())}))
 if set(allowed)-seen:raise ValueError("baseline references absent accounts")
 if not out:raise ValueError("empty account export")
 return dict(accounts=sorted(out,key=lambda r:r["account"]),held=sum(bool(r["findings"]) for r in out))
def main():
 p=argparse.ArgumentParser();p.add_argument("baseline");p.add_argument("export");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.baseline),read(a.export))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid entitlement records:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(bool(r["held"]))
if __name__=="__main__":sys.exit(main())
