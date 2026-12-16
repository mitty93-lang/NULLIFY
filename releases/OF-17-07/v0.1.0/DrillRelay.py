# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,sys
from pathlib import Path
def read(p):
 with Path(p).open("rb") as f: b=f.read(1000001)
 if len(b)>1000000: raise ValueError("input too large")
 def pairs(items):
  out={}
  for k,v in items:
   if k in out: raise ValueError("duplicate JSON property")
   out[k]=v
  return out
 return json.loads(b,object_pairs_hook=pairs)

def label(x):
 if not isinstance(x,str) or not x or len(x)>160 or x.strip()!=x or any(ord(c)<32 for c in x): raise ValueError("invalid label")
 return x
def minute(n):
 if type(n) is not int or not 0<=n<=10080: raise ValueError("invalid elapsed minute")
 return n
def review(plan,log):
 if plan["schema"]!=1 or log["schema"]!=1 or label(plan["exercise"])!=label(log["exercise"]): raise ValueError("wrong schema or exercise")
 p={}; events={}
 for x in plan["handoffs"]:
  k=label(x["id"]);a=label(x["from"]);b=label(x["to"]);owner=label(x["owner"]);sla=minute(x["max_minutes"]);prev=x["after"]
  if k in p or a==b or not sla or (prev is not None and prev not in p): raise ValueError("duplicate, self, zero, or out-of-order expected handoff")
  p[k]=(a,b,owner,sla,prev)
 if not p: raise ValueError("empty handoff plan")
 for e in log["events"]:
  k=label(e["id"]);kind=e["event"];role=label(e["role"]);t=minute(e["minute"])
  if k not in p or kind not in {"sent","accepted"} or (k,kind) in events: raise ValueError("unexpected or duplicate event")
  events[k,kind]=(t,role)
 rows=[]; checked={}
 for k,(a,b,owner,sla,prev) in p.items():
  s=events.get((k,"sent"));r=events.get((k,"accepted"));flags=[]
  if s is None: flags.append("missing_send")
  elif s[1]!=a: flags.append("wrong_sender")
  if r is None: flags.append("missing_accept")
  elif r[1]!=b: flags.append("wrong_recipient")
  elapsed=None
  if s and r:
   elapsed=r[0]-s[0]
   if elapsed<0: flags.append("accepted_before_send")
   elif elapsed>sla: flags.append("late_acceptance")
  if prev and s:
   upstream=events.get((prev,"accepted"))
   predecessor=checked[prev]
   if not upstream or upstream[0]>s[0] or predecessor["findings"]: flags.append("predecessor_not_cleared")
  rows.append(dict(id=k,from_role=a,to_role=b,owner=owner,sent=s,accepted=r,elapsed_minutes=elapsed,max_minutes=sla,findings=flags))
  checked[k]=rows[-1]
 return dict(exercise=plan["exercise"],decision="hold" if any(x["findings"] for x in rows) else "verified",handoffs=rows)

def main():
 p=argparse.ArgumentParser();p.add_argument("plan");p.add_argument("log");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try: r=review(read(a.plan),read(a.log))
 except (ValueError,OSError,KeyError,TypeError) as e: print("Invalid exercise input:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2))
 return 1 if r["decision"]=="hold" else 0
if __name__=="__main__":sys.exit(main())
