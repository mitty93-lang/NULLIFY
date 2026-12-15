# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile approved runner/registry policy against offline deployment receipts."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def indexed(xs,k,id_field):
    if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid list size")
    out={}
    for x in xs:
        fields(x,k);key=ident(x[id_field])
        if key in out:raise ValueError("duplicate inventory ID")
        out[key]=x
    return out
def check(x):
    fields(x,"policy runners registries")
    p=indexed(x["policy"],"pool allowed_zone","pool")
    g=indexed(x["registries"],"registry zone immutable","registry")
    r=indexed(x["runners"],"runner pool registry ephemeral identity_scoped","runner")
    if not p or not g:raise ValueError("empty boundary policy or registry inventory")
    for rec in p.values():ident(rec["allowed_zone"])
    for rec in g.values():
        ident(rec["zone"])
        if type(rec["immutable"]) is not bool:raise ValueError("invalid registry control")
    results=[];observed=set()
    for k,i in sorted(r.items()):
        pool=ident(i["pool"]);reg=ident(i["registry"]);flags=[]
        observed.add(pool)
        if any(type(i[q]) is not bool for q in ("ephemeral","identity_scoped")):raise ValueError("invalid runner control")
        if pool not in p:flags.append("unapproved_pool")
        if reg not in g:flags.append("unapproved_registry")
        else:
            if pool in p and p[pool]["allowed_zone"]!=g[reg]["zone"]:flags.append("registry_zone_mismatch")
            if not g[reg]["immutable"]:flags.append("registry_mutability")
        if not i["ephemeral"]:flags.append("persistent_runner")
        if not i["identity_scoped"]:flags.append("identity_scope_missing")
        results.append(dict(runner=k,pool=pool,flags=flags))
    missing=sorted(p.keys()-observed)
    return {"schema":"runner-boundary/v1","runners":results,"missing_pools":missing,
            "held":sum(bool(r["flags"]) for r in results)+len(missing)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().review.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=check(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("RunnerBoundary: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
