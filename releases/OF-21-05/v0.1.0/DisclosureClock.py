# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import date,timedelta
from pathlib import Path
def load(p):
 with Path(p).open("rb") as r:b=r.read(1000001)
 if len(b)>1000000:raise ValueError("input too large")
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise ValueError("duplicate JSON property")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def label(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}",s):raise ValueError("invalid opaque ID")
 return s
def day(s):
 d=date.fromisoformat(s)
 if d.isoformat()!=s:raise ValueError("noncanonical date")
 return d
def review(p,c,now):
 if p["schema"]!=1 or c["schema"]!=1 or label(p["program"])!=label(c["program"]):raise ValueError("invalid program")
 channels={}
 for x in p["channels"]:
  k=label(x["id"]); a=x["ack_days"]; t=x["triage_days"]
  if k in channels or type(a)!=int or type(t)!=int or not 0<=a<=t<=365:raise ValueError("invalid channel windows")
  channels[k]=(label(x["owner"]),a,t)
 seen=set();out=[]
 for x in c["cases"]:
  k=label(x["id"]); channel=label(x["channel"])
  if k in seen or channel not in channels:raise ValueError("duplicate or unknown-channel case")
  seen.add(k);received=day(x["received"])
  if received>now:raise ValueError("future intake")
  owner,a,t=channels[channel];flags=[];last=received;phase=0;late=[]
  stages=["receipt_acknowledged","triage_recorded","coordination_approved","coordinated_close"]
  for e in x["events"]:
   stamp=day(e["date"]);label(e["reference"])
   if not last<=stamp<=now or phase==len(stages) or e["event"]!=stages[phase]:raise ValueError("impossible disclosure history")
   if phase<2 and stamp>received+timedelta(days=(a,t)[phase]):late.append(stages[phase])
   phase+=1;last=stamp
  if phase<4:flags.append(stages[phase])
  if phase<2 and now>received+timedelta(days=(a,t)[phase]):flags.append("overdue")
  out.append(dict(case=k,owner=owner,status="closed" if phase==4 else stages[phase],actions=flags,late_history=late))
 return dict(program=p["program"],cases=sorted(out,key=lambda r:("overdue" not in r["actions"],r["case"])),needs_action=sum(bool(r["actions"]) for r in out))
def main():
 p=argparse.ArgumentParser();p.add_argument("policy");p.add_argument("register");p.add_argument("--as-of",required=True);a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(load(a.policy),load(a.register),day(a.as_of))
 except (ValueError,TypeError,KeyError,OSError,AttributeError,OverflowError) as e:print("Invalid register:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(bool(r["needs_action"]))
if __name__=="__main__":sys.exit(main())
