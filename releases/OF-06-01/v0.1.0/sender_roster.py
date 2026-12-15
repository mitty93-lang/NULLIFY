# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,collections,json,re,sys
from pathlib import Path
def exact(x,k):
 if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def opaque(x):
 if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}",x):raise ValueError("invalid opaque ID")
 return x
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def review(x):
 exact(x,"revision required_tests authorized inventory receipts")
 version=opaque(x["revision"])
 def tags(a,n):
  if not isinstance(a,list) or not 1<=len(a)<=n:raise ValueError("invalid scope")
  s=set(map(opaque,a))
  if len(s)!=len(a):raise ValueError("duplicate scope")
  return s
 required=tags(x["required_tests"],64);scope=tags(x["authorized"],1000)
 if len(scope)*len(required)>50000:raise ValueError("declared scope too large")
 inventory=tags(x["inventory"],2000)
 if not isinstance(x["receipts"],list) or len(x["receipts"])>50000:raise ValueError("invalid receipt list")
 got={}; by_sender=collections.defaultdict(set)
 for r in x["receipts"]:
  exact(r,"sender test revision result receipt")
  s,t=opaque(r["sender"]),opaque(r["test"])
  v=opaque(r["revision"]);opaque(r["receipt"])
  if (s,t) in got or r["result"] not in ("pass","fail"):raise ValueError("invalid or duplicate saved test")
  got[s,t]=(v,r["result"]);by_sender[s].add(t)
 out=[]
 for s in sorted(scope|inventory|{k[0] for k in got}):
  flags=[]
  if s not in scope:flags.append("unapproved_sender")
  elif s not in inventory:flags.append("sender_missing_from_inventory")
  if s in scope:
   for t in sorted(required|by_sender[s]):
    r=got.get((s,t))
    if t not in required:flags.append("unexpected_test:"+t)
    elif r is None:flags.append("missing_test:"+t)
    elif r[0]!=version:flags.append("stale_test:"+t)
    elif r[1]!="pass":flags.append("failed_test:"+t)
  out.append(dict(sender=s,flags=flags))
 return dict(schema="sender-roster/v1",senders=out,held=sum(bool(r["flags"]) for r in out))
def main():
 p=argparse.ArgumentParser(description="Review approved sender rollout evidence");p.add_argument("rollout",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().rollout.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("file too large")
  o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (OSError,ValueError,RecursionError) as e:print("SenderRoster:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
