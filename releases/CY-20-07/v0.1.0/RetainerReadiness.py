# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys,re
from pathlib import Path
from datetime import datetime
def rd(p):
 with Path(p).open("rb") as f:b=f.read(1000001)
 if len(b)>1000000:raise ValueError("input too large")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise ValueError("duplicate JSON key")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def ident(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",s):raise ValueError("invalid reference")
 return s
def utc(s):
 t=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if t.isoformat()+"Z"!=s:raise ValueError("invalid UTC timestamp")
 return t
def minutes(v):
 if type(v)!=int or not 0<=v<=1000000:raise ValueError("invalid whole minutes")
 return v
def assess(p,r):
 if p["schema"]!=1 or r["schema"]!=1 or ident(p["retainer"])!=ident(r["retainer"]):raise ValueError("unmatched retainer")
 start,end,asof=map(utc,(p["start"],p["end"],r["as_of"]))
 if not start<end or asof<start:raise ValueError("invalid coverage interval")
 allowance,reserve=map(minutes,(p["minutes"],p["minimum_remaining"]))
 if reserve>allowance:raise ValueError("reserve exceeds allowance")
 routes={}
 for row in p["routes"]:
  k=ident(row["scenario"]);t=minutes(row["max_ack_minutes"])
  if k in routes or not t:raise ValueError("duplicate scenario or invalid deadline")
  routes[k]=(ident(row["owner"]),ident(row["channel"]),t)
 if not routes:raise ValueError("no planned scenarios")
 seen=set();latest={};usage=0
 for row in r["usage"]:
  k=ident(row["receipt"]);stamp=utc(row["time"])
  if k in seen or not start<=stamp<min(end,asof):raise ValueError("duplicate or out-of-period usage")
  seen.add(k);usage+=minutes(row["minutes"])
 for row in r["drills"]:
  k=ident(row["scenario"]);receipt=ident(row["receipt"]); sent=utc(row["sent"])
  if k not in routes or receipt in seen or not start<=sent<=asof:raise ValueError("invalid scenario receipt")
  seen.add(receipt); ack=utc(row["ack"]) if row["ack"] is not None else None
  if ack and not sent<=ack<=asof:raise ValueError("invalid acknowledgement")
  if k in latest and latest[k][0]==sent:raise ValueError("ambiguous drill time")
  if k not in latest or latest[k][0]<sent:latest[k]=(sent,ack,ident(row["channel"]))
 rows=[]
 for k,(owner,channel,limit) in sorted(routes.items()):
  flags=[]; seconds=None
  if k not in latest:flags.append("unexercised")
  else:
   sent,ack,actual=latest[k]
   if actual!=channel:flags.append("wrong_channel")
   if sent>=end:flags.append("outside_coverage")
   if ack is None:flags.append("no_ack")
   else:
    seconds=int((ack-sent).total_seconds())
    if seconds>limit*60:flags.append("late_ack")
  rows.append(dict(scenario=k,owner=owner,findings=flags,ack_seconds=seconds))
 remaining=allowance-usage; good=asof<end and remaining>=reserve and not any(x["findings"] for x in rows)
 return dict(decision="ready" if good else "hold",active=asof<end,used_minutes=usage,remaining_minutes=remaining,minimum_remaining=reserve,scenarios=rows)
def main():
 p=argparse.ArgumentParser();p.add_argument("contract");p.add_argument("records");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=assess(rd(a.contract),rd(a.records))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid saved retainer records:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
