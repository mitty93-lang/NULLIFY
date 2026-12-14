# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved certification decisions against an approved review scope."""
import argparse,datetime,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque reference")
    return x
def date(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("invalid date")
    return datetime.date.fromisoformat(x)
def distinct(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def index(xs,keys):
    if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid item count")
    d={}
    for r in xs:
        fields(r,keys);k=ident(r["grant"])
        if k in d:raise ValueError("duplicate grant")
        d[k]=r
    return d
def run(x):
    fields(x,"as_of scope decisions")
    at=date(x["as_of"])
    scope=index(x["scope"],"grant subject reviewer")
    decisions=index(x["decisions"],"grant reviewer choice expires evidence")
    if not scope or decisions.keys()-scope.keys():raise ValueError("empty or unmatched scope")
    out=[]
    for k,s in sorted(scope.items()):
        reviewer=ident(s["reviewer"]);subject=ident(s["subject"])
        if reviewer.casefold()==subject.casefold():raise ValueError("self-review is not an approved scope")
        d=decisions.get(k)
        if not d:status="missing"
        else:
            if d["choice"] not in ("keep","remove"):raise ValueError("invalid decision")
            reported=ident(d["reviewer"])
            if d["evidence"] is not None:ident(d["evidence"])
            end=None if d["expires"] is None else date(d["expires"])
            if reported!=reviewer:status="reviewer_mismatch"
            elif d["evidence"] is None:status="missing_evidence"
            elif d["choice"]=="keep":status="closed_keep" if end is not None and end>=at else "expired_or_missing_expiry"
            elif end is not None:raise ValueError("removal must not have a renewal expiry")
            else:status="closed_remove"
        out.append(dict(grant=k,status=status))
    return {"schema":"review-closure/v1","grants":out,"held":sum(not r["status"].startswith("closed_") for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("plan",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().plan.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=run(json.loads(b.decode(),object_pairs_hook=distinct));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("ReviewClosure: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
