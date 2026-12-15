# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Audit saved AI policy event metadata and operational handoff ownership."""
import argparse,json,re,sys
from datetime import date,timedelta
from pathlib import Path

def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def token(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque ID")
def day(x):return date.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def rows(x,limit):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("expected bounded record array")
    return x

def audit(d):
    shape(d,"days end policies events")
    end=day(d["end"]); n=d["days"]
    if type(n) is not int or not 1<=n<=366:raise ValueError("invalid day count")
    first=end-timedelta(days=n-1)
    output={}
    for p in rows(d["policies"],10000):
        shape(p,"policy owner budget")
        k=token(p["policy"]); owner=token(p["owner"]); budget=p["budget"]
        if k in output or type(budget) is not int or not 0<=budget<=50000:raise ValueError("invalid or duplicate policy")
        output[k]=dict(policy=k,owner=owner,budget=budget,allowed=0,blocked=0,exception=0,handoffs=[])
    if not output:raise ValueError("no policy baseline")
    seen=set(); outside=0
    for r in rows(d["events"],50000):
        shape(r,"event policy date result handoff")
        rid=token(r["event"]); policy=token(r["policy"]); dt=day(r["date"]); result=r["result"]; target=r["handoff"]
        if target is not None:token(target)
        if rid in seen or policy not in output or dt>end or result not in ("allowed","blocked","exception"):
            raise ValueError("duplicate, unknown, future or invalid event")
        seen.add(rid)
        if dt<first:outside+=1;continue
        q=output[policy];q[result]+=1
        if result!="allowed" and target!=q["owner"]:
            q["handoffs"].append(dict(event=rid,finding="missing_handoff" if target is None else "wrong_team"))
    results=[]
    for _,q in sorted(output.items()):
        q["over_budget"]=max(q["exception"]-q["budget"],0)
        q["handoffs"].sort(key=lambda x:x["event"])
        results.append(q)
    return dict(start=first.isoformat(),end=end.isoformat(),excluded_events=outside,policies=results,review_needed=any(q["over_budget"] or q["handoffs"] for q in results))

def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        out=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,OverflowError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(out["review_needed"])
if __name__=="__main__":sys.exit(main())
