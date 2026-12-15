# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Audit saved managed-browser rollout records without touching devices."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def word(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque ID")
def day(x):return date.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(x,key,n):
    if not isinstance(x,list) or len(x)>30000:raise ValueError("expected bounded array")
    d={}
    for r in x:
        shape(r,n); k=word(r[key])
        if k in d:raise ValueError("duplicate identifier")
        d[k]=r
    return d
def audit(x):
    shape(x,"as_of waves inventory exceptions"); now=day(x["as_of"])
    waves=index(x["waves"],"wave","wave revision due")
    assets=index(x["inventory"],"device","device wave installed revision")
    ex=index(x["exceptions"],"device","device from_revision to_revision expires receipt")
    if not waves or not assets or not ex.keys()<=assets.keys():raise ValueError("missing rollout data or orphan exception")
    progress={}
    for k,r in waves.items():
        word(r["revision"]);day(r["due"])
        progress[k]=dict(current=0,excepted=0,pending=0,action=0)
    for r in ex.values():
        if word(r["from_revision"])==word(r["to_revision"]):raise ValueError("exception must name a revision change")
        day(r["expires"]);word(r["receipt"])
    output=[]
    for k,r in sorted(assets.items()):
        w=word(r["wave"]); rev=r["revision"]
        if w not in waves or type(r["installed"]) is not bool or (rev is not None)!=r["installed"]:
            raise ValueError("invalid device install state or wave")
        if rev is not None:word(rev)
        target=waves[w]["revision"]; expiry=ex.get(k); finding=None; active=False
        if expiry is not None and expiry["to_revision"]==target and expiry["from_revision"]==rev:
            active=day(expiry["expires"])>now
            if not active:finding="exception_expired"
        if rev==target:status="current"
        elif active:status="excepted"
        elif now<=day(waves[w]["due"]):status="pending"
        else:status="action";finding=finding or ("missing_install" if rev is None else "wrong_revision")
        row=dict(device=k,wave=w,status=status)
        if status=="excepted":row["receipt"]=expiry["receipt"]
        if status=="action":row["finding"]=finding
        progress[w][status]+=1;output.append(row)
    return dict(as_of=x["as_of"],waves=progress,devices=output,review_needed=any(r["status"]=="action" for r in output))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (OSError,ValueError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(r["review_needed"])
if __name__=="__main__":sys.exit(main())
