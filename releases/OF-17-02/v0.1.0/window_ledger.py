# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review approved OT access windows and recorded operator closeouts offline."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("expected opaque identifier")
    return x
def second(x):
    if type(x) is not int or not 0<=x<=4102444800:raise ValueError("timestamp outside range")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def index(xs,keys,times):
    if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid record list")
    d={}
    for x in xs:
        fields(x,keys)
        for k,v in x.items():(second if k in times else ident)(v)
        if x["ticket"] in d:raise ValueError("duplicate ticket")
        d[x["ticket"]]=x
    return d
def audit(x):
    fields(x,"approved observed")
    plan=index(x["approved"],"ticket zone worker approver operator opens closes closeout_limit",("opens","closes","closeout_limit"))
    seen=index(x["observed"],"ticket zone worker operator start end closeout receipt",("start","end","closeout"))
    if not plan:raise ValueError("empty plan")
    out=[]
    for k in sorted(plan.keys()|seen.keys()):
        p,s=plan.get(k),seen.get(k)
        if p and (not p["opens"]<p["closes"]<=p["closeout_limit"] or len({p[n].casefold() for n in ("worker","operator","approver")})!=3):
            raise ValueError("invalid approval separation or time window")
        if s and not s["start"]<=s["end"]<=s["closeout"]:raise ValueError("invalid event sequence")
        flags=[]
        if not p:flags.append("unapproved_session")
        elif not s:flags.append("missing_session_receipt")
        else:
            if any(p[v]!=s[v] for v in ("zone","worker","operator")):flags.append("scope_or_owner_mismatch")
            if not p["opens"]<=s["start"]<=s["end"]<=p["closes"]:flags.append("outside_approved_window")
            if s["closeout"]>p["closeout_limit"]:flags.append("late_closeout")
        out.append(dict(ticket=k,flags=flags,receipt=s["receipt"] if s else None))
    return {"schema":"window-ledger/v1","rows":out,"held":sum(bool(r["flags"]) for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().review.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=audit(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("WindowLedger: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
