# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile offline semiconductor receiving and lot split evidence."""
import argparse,collections,heapq,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid lot or evidence ID")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def reconcile(x):
    fields(x,"authorized_roots lots")
    roots=x["authorized_roots"]
    if not isinstance(roots,list) or not 1<=len(roots)<=20000:raise ValueError("bad authorized root list")
    declared=set(map(ident,roots))
    if len(declared)!=len(roots):raise ValueError("duplicate authorized root")
    if not isinstance(x["lots"],list) or not 1<=len(x["lots"])<=20000:raise ValueError("bad lot list")
    lots={}
    for r in x["lots"]:
        fields(r,"lot parent part quantity receipt")
        k=ident(r["lot"]);ident(r["part"])
        if r["parent"] is not None:ident(r["parent"])
        if r["receipt"] is not None:ident(r["receipt"])
        if k in lots or type(r["quantity"]) is not int or not 1<=r["quantity"]<=10**9:
            raise ValueError("duplicate lot or bad quantity")
        lots[k]=r
    children=collections.defaultdict(list);q=[]
    for k,r in lots.items():
        p=r["parent"]
        if p is None or p not in lots:heapq.heappush(q,k)
        else:children[p].append(k)
    overspent={p for p,cs in children.items() if sum(lots[c]["quantity"] for c in cs)>lots[p]["quantity"]}
    out={}
    while q:
        k=heapq.heappop(q);r=lots[k];p=r["parent"];f=[]
        if r["receipt"] is None:f.append("missing_receipt")
        if k in overspent:f.append("split_exceeds_parent_quantity")
        if p is None and k not in declared:f.append("unauthorized_origin")
        elif p is not None:
            if p not in lots:f.append("missing_parent")
            else:
                if r["part"]!=lots[p]["part"]:f.append("part_mismatch")
                if out[p]["holds"]:f.append("parent_held")
        out[k]=dict(lot=k,holds=f)
        for c in children[k]:heapq.heappush(q,c)
    if len(out)!=len(lots):raise ValueError("cyclic lot records")
    absent=sorted(declared-lots.keys())
    invalid_roots=sorted(k for k in declared & lots.keys() if lots[k]["parent"] is not None)
    return {"schema":"lot-handoff/v1","lots":[out[k] for k in sorted(out)],"absent_roots":absent,
            "incorrect_root_declarations":invalid_roots,"held":sum(bool(o["holds"]) for o in out.values())+len(absent)+len(invalid_roots)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("batch",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().batch.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=reconcile(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (ValueError,OSError,RecursionError) as e:print("LotHandoff: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
