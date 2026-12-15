# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,collections,json,re,sys
from pathlib import Path
PHASES=("build","review","publish")
def opaque(x):
 if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
 return x
def unique(xs):
 d={}
 for k,v in xs:
  if k in d:raise ValueError("duplicate field")
  d[k]=v
 return d
def audit(xs):
 if not isinstance(xs,list) or not 1<=len(xs)<=30000:raise ValueError("invalid receipt list")
 records=collections.defaultdict(dict)
 for x in xs:
  if not isinstance(x,dict) or set(x)!={"release","phase","actor","time","sha256"}:raise ValueError("unexpected fields")
  k,p=opaque(x["release"]),opaque(x["phase"]);opaque(x["actor"])
  if p not in PHASES or p in records[k] or type(x["time"]) is not int or not 0<=x["time"]<=4102444800:
   raise ValueError("invalid or repeated phase")
  if not isinstance(x["sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",x["sha256"]):raise ValueError("invalid SHA-256")
  records[k][p]=x
 out=[]
 for k,r in sorted(records.items()):
  present=[r[p] for p in PHASES if p in r];missing=[p for p in PHASES if p not in r]
  flags=[]
  if missing:flags.append("missing_phase")
  if len({v["sha256"] for v in present})!=1:flags.append("digest_changed")
  if any(a["time"]>=b["time"] for a,b in zip(present,present[1:])):flags.append("out_of_order")
  if "build" in r and "review" in r and r["build"]["actor"].casefold()==r["review"]["actor"].casefold():flags.append("self_review")
  out.append(dict(release=k,missing=missing,flags=flags))
 return dict(schema="release-sequence/v1",checks=out,held=sum(bool(r["flags"]) for r in out))
def main():
 p=argparse.ArgumentParser(description="Review saved release phase receipts");p.add_argument("file",type=Path)
 print("Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
 try:
  with p.parse_args().file.open("rb") as f:b=f.read(4194305)
  if len(b)>4194304:raise ValueError("input too large")
  o=audit(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
 except (ValueError,OSError,RecursionError) as e:print("ReleaseSequence:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
