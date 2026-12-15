# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Evaluate inherited guardrail evidence in a declared landing-zone hierarchy."""
import argparse,heapq,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque identifier")
    return x
def controls(x):
    if not isinstance(x,dict) or len(x)>64 or any(type(v) is not bool for v in x.values()):
        raise ValueError("expected a bounded boolean control map")
    return {ident(k):v for k,v in x.items()}
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def assess(x):
    fields(x,"required zones")
    required=controls(x["required"])
    if not required or not isinstance(x["zones"],list) or not 1<=len(x["zones"])<=10000:
        raise ValueError("empty or excessive plan")
    values={};parents={};enabled={}
    for z in x["zones"]:
        fields(z,"zone parent enabled controls")
        k=ident(z["zone"])
        if k in values or type(z["enabled"]) is not bool:raise ValueError("duplicate zone or invalid flag")
        values[k]=controls(z["controls"])
        if values[k].keys()-required.keys():raise ValueError("unknown guardrail")
        parents[k]=None if z["parent"] is None else ident(z["parent"])
        enabled[k]=z["enabled"]
    children={k:[] for k in values};q=[]
    for k,p in parents.items():
        if p is None:q.append(k)
        elif p not in values:raise ValueError("unknown parent")
        else:children[p].append(k)
    heapq.heapify(q);resolved={};out=[]
    while q:
        k=heapq.heappop(q)
        effective=resolved.get(parents[k],{}).copy()
        effective.update({t:(v,k) for t,v in values[k].items()})
        resolved[k]=effective
        for p in children[k]:heapq.heappush(q,p)
        if enabled[k]:
            for name,want in sorted(required.items()):
                got,where=effective.get(name,(None,None))
                out.append(dict(zone=k,control=name,origin=where,status="missing" if got is None else "matches" if got==want else "mismatch"))
    if len(resolved)!=len(values):raise ValueError("cyclic inheritance")
    if not out:raise ValueError("no enabled review scopes")
    return {"schema":"guardrail-tree/v1","rows":out,"held":sum(r["status"]!="matches" for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("export",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().export.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=assess(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("GuardrailTree: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
