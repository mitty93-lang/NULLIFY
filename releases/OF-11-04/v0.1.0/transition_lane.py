# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Check migration prerequisites and profile coverage from a user-approved inventory."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid ID")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def evaluate(x):
    if not isinstance(x,dict) or set(x)!={"desired","components"}:raise ValueError("invalid input keys")
    desired=ident(x["desired"])
    rows=x["components"]
    if not isinstance(rows,list) or not 1<=len(rows)<=20000:raise ValueError("invalid component count")
    by={}
    for r in rows:
        if not isinstance(r,dict) or set(r)!={"id","observed","planned","owner","wave","requires"}:raise ValueError("invalid component record")
        k=ident(r["id"]);ident(r["observed"]);ident(r["planned"]);ident(r["owner"])
        if k in by or type(r["wave"]) is not int or not 0<=r["wave"]<=10000:raise ValueError("duplicate or invalid wave")
        if not isinstance(r["requires"],list) or len(r["requires"])>256:raise ValueError("invalid dependencies")
        req=list(map(ident,r["requires"]))
        if len(set(req))!=len(req):raise ValueError("duplicate dependency")
        by[k]=r
    out=[]
    for k,r in sorted(by.items()):
        flags=[]
        if r["observed"]!=desired and r["planned"]!=desired:flags.append("target_profile_not_planned")
        for p in sorted(r["requires"]):
            dep=by.get(p)
            if dep is None:flags.append("missing_component:"+p)
            elif dep["observed"]!=desired and dep["planned"]!=desired:flags.append("prerequisite_target_missing:"+p)
            elif dep["observed"]!=desired and dep["wave"]>=r["wave"]:flags.append("prerequisite_must_precede:"+p)
        out.append({"component":k,"owner":r["owner"],"wave":r["wave"],"current":r["observed"],"blockers":flags})
    return {"schema":"transition-lane/v1","components":out,"blocked":sum(bool(r["blockers"]) for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("inventory",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().inventory.open("rb") as f:b=f.read(4*1024*1024+1)
        if len(b)>4*1024*1024:raise ValueError("input too large")
        o=evaluate(json.loads(b.decode(),object_pairs_hook=unique))
        print(json.dumps(o,indent=2,sort_keys=True));return int(bool(o["blocked"]))
    except (OSError,ValueError,RecursionError) as e:print("TransitionLane: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
