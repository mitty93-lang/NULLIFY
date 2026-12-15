# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile stored third-party due diligence evidence against approved control requirements."""
import argparse,datetime,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("date must be YYYY-MM-DD")
    return datetime.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def indexed(xs,k):
    if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid records")
    out={}
    for x in xs:
        fields(x,k);r=ident(x["control"])
        if r in out:raise ValueError("duplicate control")
        out[r]=x
    return out
def review(x):
    fields(x,"as_of requirements evidence exceptions");at=day(x["as_of"])
    plan=indexed(x["requirements"],"control owner max_age_days permits_exception")
    evidence=indexed(x["evidence"],"control date status reference")
    exc=indexed(x["exceptions"],"control approver expires reference")
    if not plan or (evidence.keys()|exc.keys())-plan.keys():raise ValueError("empty or unexpected scope")
    out=[]
    for k,p in sorted(plan.items()):
        owner=ident(p["owner"]);n=p["max_age_days"];allow=p["permits_exception"]
        if type(n) is not int or not 0<=n<=3660 or type(allow) is not bool:raise ValueError("invalid requirement")
        e=exc.get(k);approved=False
        if e:
            ident(e["reference"]);approved=allow and ident(e["approver"]).casefold()!=owner.casefold() and day(e["expires"])>=at
        r=evidence.get(k)
        if not r:state="missing_evidence"
        else:
            age=(at-day(r["date"])).days;ident(r["reference"])
            if r["status"] not in ("pass","fail") or age<0:raise ValueError("future or invalid evidence")
            if age>n:state="stale_evidence"
            elif r["status"]=="pass":state="accepted"
            else:state="accepted_exception" if approved else "failed_control"
        out.append(dict(control=k,owner=owner,state=state))
    return {"schema":"covenant-review/v1","controls":out,"held":sum(not r["state"].startswith("accepted") for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("assessment",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().assessment.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("file too large")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (ValueError,OSError,RecursionError) as e:print("CovenantReview: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
