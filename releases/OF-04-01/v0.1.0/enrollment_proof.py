# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved workforce MFA and recovery drill receipts over approved scope."""
import argparse,datetime,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("invalid UTC calendar date")
    return datetime.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def indexed(xs,k):
    if not isinstance(xs,list) or len(xs)>25000:raise ValueError("invalid row list")
    out={}
    for x in xs:
        fields(x,k);key=ident(x["person"]),ident(x["application"])
        if key in out:raise ValueError("duplicate rollout seat")
        out[key]=x
    return out
def audit(x):
    fields(x,"as_of seats receipts");at=day(x["as_of"])
    plan=indexed(x["seats"],"person application owner enrollment_revision max_drill_age_days")
    proof=indexed(x["receipts"],"person application enrollment_revision enrolled recovery_drill_date receipt")
    if not plan or proof.keys()-plan.keys():raise ValueError("empty or unapproved rollout scope")
    result=[]
    for (person,app),p in sorted(plan.items()):
        owner=ident(p["owner"]);version=ident(p["enrollment_revision"]);n=p["max_drill_age_days"]
        if type(n) is not int or not 0<=n<=3660:raise ValueError("invalid drill interval")
        r=proof.get((person,app));flags=[]
        if not r:flags.append("missing_receipt")
        else:
            ident(r["receipt"])
            if type(r["enrolled"]) is not bool:raise ValueError("invalid enrollment status")
            if ident(r["enrollment_revision"])!=version:flags.append("stale_rollout")
            if not r["enrolled"]:flags.append("not_enrolled")
            d=None if r["recovery_drill_date"] is None else day(r["recovery_drill_date"])
            if d is not None and d>at:raise ValueError("future drill")
            if d is None or (at-d).days>n:flags.append("missing_or_stale_drill")
        result.append(dict(person=person,application=app,owner=owner,flags=flags))
    return {"schema":"enrollment-proof/v1","review":result,"held":sum(bool(r["flags"]) for r in result)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("file",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().file.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=audit(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("EnrollmentProof: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
