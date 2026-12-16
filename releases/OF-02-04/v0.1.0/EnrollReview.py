# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def read(p):
 with Path(p).open("rb") as f:b=f.read(1500001)
 if len(b)>1500000:raise ValueError("input too large")
 def pairs(it):
  d={}
  for k,v in it:
   if k in d:raise ValueError("duplicate key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def name(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",s):raise ValueError("invalid opaque label")
 return s
def day(s):
 d=date.fromisoformat(s)
 if d.isoformat()!=s:raise ValueError("expected ISO calendar date")
 return d
def indexed(rows):
 out={}
 for r in rows:
  k=name(r["id"])
  if k in out:raise ValueError("duplicate device")
  out[k]=r
 return out
def review(p,x):
 if p["schema"]!=1 or x["schema"]!=1 or name(p["fleet"])!=name(x["fleet"]):raise ValueError("wrong fleet or schema")
 now=day(p["as_of"]);maxage=p["fresh_days"]
 if type(maxage)!=int or not 1<=maxage<=365:raise ValueError("invalid freshness policy")
 required=p["profiles"]
 if not isinstance(required,dict) or not required:raise ValueError("no policy profiles")
 for k,apps in required.items():
  name(k)
  if not isinstance(apps,list) or not apps or len(set(map(name,apps)))!=len(apps):raise ValueError("empty or duplicate approved apps")
 approved=indexed(p["inventory"]);observed=indexed(x["observations"])
 if not approved:raise ValueError("empty inventory")
 rows=[]
 for k in sorted(set(approved)|set(observed)):
  a=approved.get(k);o=observed.get(k)
  if a is None:
   rows.append(dict(device=k,owner=None,findings=["unrecognized_device"]));continue
  profile=name(a["profile"]);owner=name(a["owner"])
  if profile not in required:raise ValueError("unknown approved profile")
  issues=[];missing=[]
  if o is None:issues=["missing_observation"]
  else:
   seen=day(o["observed"])
   if seen>now or type(o["enrolled"])!=bool or not isinstance(o["managed_apps"],list):raise ValueError("invalid observation")
   apps=set(map(name,o["managed_apps"]))
   if len(apps)!=len(o["managed_apps"]):raise ValueError("duplicate managed app")
   if (now-seen).days>maxage:issues.append("stale_observation")
   if name(o["profile"])!=profile:issues.append("wrong_profile")
   if not o["enrolled"]:issues.append("not_enrolled")
   missing=sorted(set(required[profile])-apps)
   if missing:issues.append("required_apps_missing")
  rows.append(dict(device=k,owner=owner,findings=issues,missing_managed_apps=missing))
 return dict(fleet=p["fleet"],decisions=rows,held=sum(bool(r["findings"]) for r in rows))
def main():
 p=argparse.ArgumentParser();p.add_argument("approved");p.add_argument("observed");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(read(a.approved),read(a.observed))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid records:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(bool(r["held"]))
if __name__=="__main__":sys.exit(main())
