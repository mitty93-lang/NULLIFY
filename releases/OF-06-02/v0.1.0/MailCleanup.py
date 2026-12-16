# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,json,re,sys
from datetime import datetime
from pathlib import Path
def load(p):
 with Path(p).open("rb") as r:b=r.read(1500001)
 if len(b)>1500000:raise ValueError("input too large")
 def pairs(it):
  d={}
  for k,v in it:
   if k in d:raise ValueError("duplicate JSON property")
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def key(s):
 if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}",s):raise ValueError("invalid opaque identifier")
 return s
def time(s):
 d=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
 if d.isoformat()+"Z"!=s:raise ValueError("timestamp must be canonical UTC")
 return d
def review(p,x):
 if p["schema"]!=1 or x["schema"]!=1 or key(p["case"])!=key(x["case"]):raise ValueError("wrong case or schema")
 cutoff=time(p["cutoff"]); expected={}; receipts={}
 for a in p["targets"]:
  k=(key(a["mailbox_id"]),key(a["message_id"]))
  if k in expected or a["action"] not in {"quarantine","remove"}:raise ValueError("duplicate or invalid expected action")
  expected[k]=(a["action"],key(a["owner"]))
 if not expected:raise ValueError("empty cleanup scope")
 disallowed=[]; known=set()
 for r in x["events"]:
  k=(key(r["mailbox_id"]),key(r["message_id"])); eid=key(r["receipt_id"])
  if eid in known:raise ValueError("duplicate receipt")
  known.add(eid);stamp=time(r["time"])
  if stamp>cutoff:raise ValueError("event after review cutoff")
  if r["state"] not in {"queued","failed","applied","verified_absent","restored"}:raise ValueError("unknown event state")
  if k not in expected:disallowed.append(dict(mailbox=k[0],message=k[1],receipt=eid));continue
  receipts.setdefault(k,[]).append((stamp,eid,r["state"],key(r["action"])))
 rows=[]
 for k,(action,owner) in sorted(expected.items()):
  trail=sorted(receipts.get(k,[]));flags=[];last="missing"
  prior=None
  for stamp,eid,state,observed_action in trail:
   if prior==stamp:raise ValueError("ambiguous equal timestamps for one target")
   prior=stamp
   if observed_action!=action:flags.append("wrong_action");continue
   if state=="verified_absent" and last!="applied":flags.append("verification_without_applied_action")
   if state=="restored" and last not in {"applied","verified_absent"}:flags.append("restore_without_applied_action")
   last=state
  if last!="verified_absent":flags.append("not_verified_absent")
  rows.append(dict(mailbox=k[0],message=k[1],owner=owner,expected_action=action,last_state=last,receipt_ids=[r[1] for r in trail],findings=sorted(set(flags))))
 return dict(case=p["case"],rows=rows,unexpected=sorted(disallowed,key=lambda z:(z["mailbox"],z["message"],z["receipt"])),decision="hold" if disallowed or any(r["findings"] for r in rows) else "verified")
def main():
 p=argparse.ArgumentParser();p.add_argument("approved");p.add_argument("receipts");a=p.parse_args()
 print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:r=review(load(a.approved),load(a.receipts))
 except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:print("Invalid cleanup evidence:",e,file=sys.stderr);return 2
 print(json.dumps(r,sort_keys=True,indent=2));return int(r["decision"]=="hold")
if __name__=="__main__":sys.exit(main())
