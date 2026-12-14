# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Score an offline incident readiness drill against ordered escalation cutoffs."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}",x):raise ValueError("invalid role label")
    return x
def integer(x,a,b):
    if type(x) is not int or not a<=x<=b:raise ValueError("invalid timeline boundary")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def assess(x):
    fields(x,"stages receipts")
    if not isinstance(x["stages"],list) or not 1<=len(x["stages"])<=100:raise ValueError("invalid stages")
    if not isinstance(x["receipts"],list) or len(x["receipts"])>10000:raise ValueError("invalid receipts")
    stages={}
    for s in x["stages"]:
        fields(s,"stage primary fallback primary_window fallback_window")
        k=ident(s["stage"])
        if k in stages or ident(s["primary"])==ident(s["fallback"]):raise ValueError("duplicate stage or same fallback")
        integer(s["primary_window"],1,86400);integer(s["fallback_window"],1,86400)
        stages[k]=s
    receipts={}
    for r in x["receipts"]:
        fields(r,"stage actor second")
        k,actor=ident(r["stage"]),ident(r["actor"])
        if k not in stages or actor not in (stages[k]["primary"],stages[k]["fallback"]) or (k,actor) in receipts:
            raise ValueError("unknown or repeated stage/actor")
        receipts[k,actor]=integer(r["second"],0,17280000)
    ready_at=0
    rows=[]
    for k,s in stages.items():
        p,f=receipts.get((k,s["primary"])),receipts.get((k,s["fallback"]))
        if ready_at is None:
            status="blocked_by_prior_stage"
        else:
            cutoff=ready_at+s["primary_window"]
            end=cutoff+s["fallback_window"]
            if p is not None and ready_at<=p<=cutoff:
                status="primary_accepted";ready_at=p
            elif f is not None and cutoff<f<=end:
                status="fallback_accepted";ready_at=f
            else:
                status="no_timely_acknowledgement";ready_at=None
        rows.append({"stage":k,"status":status,"accepted_at":ready_at})
    return {"schema":"escalation-clock/v1","ready":ready_at is not None,"stages":rows}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("drill",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().drill.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=assess(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(not o["ready"])
    except (ValueError,OSError,RecursionError) as e:print("EscalationClock: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
