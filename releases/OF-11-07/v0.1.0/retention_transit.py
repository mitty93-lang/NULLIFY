# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Calculate worst-case cumulative retention through a declared acyclic data flow."""
import argparse,hashlib,heapq,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid store ID")
    return x
def days(x):
    if type(x) is not int or not 0<=x<=36500:raise ValueError("invalid day count")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def review(x):
    fields(x,"limit_days stores flows")
    limit=days(x["limit_days"])
    if not limit or not isinstance(x["stores"],dict) or not 1<=len(x["stores"])<=20000:raise ValueError("invalid policy or store count")
    dwell={ident(k):days(v) for k,v in x["stores"].items()}
    parents=dict.fromkeys(dwell,0);child={k:[] for k in dwell};used=set()
    if not isinstance(x["flows"],list) or len(x["flows"])>100000:raise ValueError("invalid flow list")
    for edge in x["flows"]:
        if not isinstance(edge,list) or len(edge)!=2:raise ValueError("two store IDs required")
        a,b=map(ident,edge)
        if a not in dwell or b not in dwell or a==b or (a,b) in used:raise ValueError("unknown or duplicate causal flow")
        used.add((a,b));child[a].append(b);parents[b]+=1
    queue=[k for k,v in parents.items() if not v];heapq.heapify(queue)
    longest=dwell.copy();pres={};processed=0
    while queue:
        a=heapq.heappop(queue);processed+=1
        for b in child[a]:
            n=longest[a]+dwell[b]
            if n>longest[b] or (n==longest[b] and a<pres.get(b,"~")):
                longest[b]=n;pres[b]=a
            parents[b]-=1
            if not parents[b]:heapq.heappush(queue,b)
    if processed!=len(dwell):raise ValueError("cyclic flows need a separately bounded model")
    rows=[dict(store=k,max_age_days=v,excess_days=max(0,v-limit),worst_parent=pres.get(k)) for k,v in sorted(longest.items())]
    return dict(schema="retention-transit/v1",limit_days=limit,stores=rows,over_limit=sum(bool(r["excess_days"]) for r in rows))
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("flows",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().flows.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(bool(o["over_limit"]))
    except (ValueError,OSError,RecursionError) as e:print("RetentionTransit: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
