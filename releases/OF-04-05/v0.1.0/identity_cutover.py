# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Evaluate offline workload identity cutover evidence."""
import argparse,datetime,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def obj(x,s):
 if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def label(x):
 if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
 return x
def day(x):
 if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("expected UTC calendar date")
 return datetime.date.fromisoformat(x)
def duration(x):
 if type(x) is not int or not 1<=x<=31536000:raise ValueError("invalid lifetime")
 return x
def index(xs,s):
 if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid records")
 d={}
 for x in xs:
  obj(x,s);k=label(x["workload"])
  if k in d:raise ValueError("duplicate workload")
  d[k]=x
 return d
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def review(x):
 obj(x,"as_of plan receipts"); at=day(x["as_of"])
 p=index(x["plan"],"workload target legacy deadline max_ttl_seconds")
 r=index(x["receipts"],"workload target tested_on legacy_retired_on observed_ttl_seconds evidence")
 if not p or r.keys()-p.keys():raise ValueError("empty or unmatched scope")
 out=[]
 for k,z in sorted(p.items()):
  target,legacy=label(z["target"]),label(z["legacy"]);deadline=day(z["deadline"]);limit=duration(z["max_ttl_seconds"])
  if target==legacy:raise ValueError("target equals legacy")
  f=[];receipt=r.get(k)
  if not receipt:f.append("missing_receipt")
  else:
   label(receipt["evidence"]); done=day(receipt["tested_on"]); ttl=duration(receipt["observed_ttl_seconds"])
   off=None if receipt["legacy_retired_on"] is None else day(receipt["legacy_retired_on"])
   if done>at or off is not None and (off>at or off<done):raise ValueError("impossible receipt timeline")
   if label(receipt["target"])!=target:f.append("wrong_identity")
   if ttl>limit:f.append("lifetime_exceeds_limit")
   if off is None and at>=deadline:f.append("legacy_retirement_missing")
   if off is not None and off>deadline:f.append("legacy_retirement_late")
  out.append(dict(workload=k,flags=f))
 return {"schema":"identity-cutover/v1","review":out,"held":sum(bool(r["flags"]) for r in out)}
def main():
 p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
 print("Created by "+CREDIT,file=sys.stderr)
 try:
  with p.parse_args().review.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("IdentityCutover: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
