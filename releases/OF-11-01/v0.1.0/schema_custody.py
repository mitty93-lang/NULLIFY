# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare inventory tags and custodians against a declared classification taxonomy."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def obj(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}",x):raise ValueError("invalid opaque identifier")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def labels(x,lo,hi):
    if not isinstance(x,list) or not lo<=len(x)<=hi:raise ValueError("invalid label count")
    vals=list(map(ident,x))
    if len(set(vals))!=len(vals):raise ValueError("duplicate label")
    return vals
def check(x):
    obj(x,"classes tags inventory")
    order={name:i for i,name in enumerate(labels(x["classes"],2,64))}
    if not isinstance(x["tags"],dict) or not 1<=len(x["tags"])<=256:raise ValueError("invalid tag policy")
    rules={ident(k):ident(v) for k,v in x["tags"].items()}
    if set(rules.values())-order.keys():raise ValueError("unknown classification")
    if not isinstance(x["inventory"],list) or not 1<=len(x["inventory"])<=30000:raise ValueError("invalid inventory size")
    seen=set();out=[]
    for r in x["inventory"]:
        obj(r,"dataset column tags declared owner")
        k=ident(r["dataset"]),ident(r["column"])
        if k in seen:raise ValueError("duplicate column")
        seen.add(k)
        ts=labels(r["tags"],0,64)
        declared=r["declared"] if r["declared"] is None else ident(r["declared"])
        owner=r["owner"] if r["owner"] is None else ident(r["owner"])
        if declared is not None and declared not in order:raise ValueError("unknown declared classification")
        known=[rules[t] for t in ts if t in rules]
        floor=max(known,key=order.get) if known else None
        flags=[]
        if not ts or set(ts)-rules.keys():flags.append("tag_coverage_incomplete")
        if declared is None:flags.append("missing_classification")
        elif floor and order[declared]<order[floor]:flags.append("classification_below_required")
        if owner is None and max(order.get(floor,0),order.get(declared,0))>0:flags.append("missing_sensitive_owner")
        out.append(dict(dataset=k[0],column=k[1],minimum=floor,holds=flags))
    return {"schema":"schema-custody/v1","columns":sorted(out,key=lambda r:(r["dataset"],r["column"])),
            "held":sum(bool(r["holds"]) for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("inventory",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().inventory.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=check(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (ValueError,OSError,RecursionError) as e:print("SchemaCustody: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
