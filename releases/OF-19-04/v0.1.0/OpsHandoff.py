# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys
from datetime import datetime,timezone,timedelta
from pathlib import Path

CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"

def token(x):
 if not isinstance(x,str) or not x.strip() or len(x)>160 or any(ord(c)<32 or ord(c)==127 for c in x): raise ValueError("expected bounded nonempty label")
 return x

def rows(values,key):
 if not isinstance(values,list) or not values or len(values)>10000: raise ValueError("expected 1 to 10000 rows")
 out={}
 for row in values:
  k=token(row[key])
  if k in out: raise ValueError("duplicate "+key)
  out[k]=row
 return out

def ts(s):
 s=token(s)
 if len(s)!=20 or not s.endswith("Z"): raise ValueError("expected UTC YYYY-MM-DDTHH:MM:SSZ")
 d=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=s: raise ValueError("noncanonical UTC value")
 return d.replace(tzinfo=timezone.utc)

def unique_pairs(pairs):
 result={}
 for key,value in pairs:
  if key in result: raise ValueError("duplicate JSON key")
  result[key]=value
 return result

def load(path):
 with Path(path).open("rb") as inp: data=inp.read(2_000_001)
 if len(data)>2_000_000: raise ValueError("input exceeds two million bytes")
 return json.loads(data, object_pairs_hook=unique_pairs)

def review(policy,observations,as_of):
 if policy["schema"]!=1 or observations["schema"]!=1: raise ValueError("unsupported schema")
 limits=rows(policy["requirements"],"id")
 found=rows(observations["observations"],"id") if observations["observations"] else {}
 extra=set(found)-set(limits)
 if extra: raise ValueError("observations reference controls outside this policy")
 items=[]
 for k,p in sorted(limits.items()):
  owner,channel,category=map(token,(p["owner"],p["channel"],p["category"]))
  if category not in {"control","support","escalation"}: raise ValueError("invalid category")
  age=p["max_age_hours"]; window=p["ack_minutes"]
  if type(age) is not int or not 1<=age<=8760 or type(window) is not int or not 1<=window<=10080: raise ValueError("policy integer out of bounds")
  o=found.get(k); evidence=None; notes=[]
  if o is None: notes=["missing"]
  else:
   evidence=token(o["evidence_id"])
   observed=ts(o["observed_at"]); ack=ts(o["acknowledged_at"]) if o["acknowledged_at"] is not None else None
   if observed>as_of or (ack is not None and not observed<=ack<=as_of): raise ValueError("future or inconsistent evidence")
   if as_of-observed>timedelta(hours=age): notes.append("stale")
   if token(o["exercised_channel"])!=channel: notes.append("wrong_channel")
   if o["result"] not in {"pass","fail"}: raise ValueError("unknown result")
   if o["result"]=="fail": notes.append("exercise_failed")
   if category in {"support","escalation"}:
    if ack is None: notes.append("not_acknowledged")
    elif ack-observed>timedelta(minutes=window): notes.append("late_acknowledgement")
  items.append(dict(id=k,category=category,owner=owner,expected_channel=channel,evidence_id=evidence,findings=notes))
 if {i["category"] for i in items}!={"control","support","escalation"}: raise ValueError("policy must include all three handoff categories")
 return dict(decision="hold" if any(i["findings"] for i in items) else "ready",items=items)

def main():
 p=argparse.ArgumentParser(description="Offline managed security operations handoff review")
 p.add_argument("policy");p.add_argument("evidence");p.add_argument("--as-of",required=True)
 args=p.parse_args()
 print(CREDIT,file=sys.stderr)
 try: report=review(load(args.policy),load(args.evidence),ts(args.as_of))
 except (OSError,ValueError,TypeError,AttributeError,KeyError) as ex:
  print("Invalid handoff evidence:",ex,file=sys.stderr);return 2
 print(json.dumps(report,indent=2,sort_keys=True))
 return 1 if report["decision"]=="hold" else 0
if __name__=="__main__":sys.exit(main())
