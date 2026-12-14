# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Find aggregate filtering coverage gaps and declines against approved tolerances."""
import argparse,datetime,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def exact(o,keys):
    if not isinstance(o,dict) or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def ident(s):
    if not isinstance(s,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}",s):raise ValueError("invalid opaque label")
    return s
def number(n,a,b):
    if type(n) is not int or not a<=n<=b:raise ValueError("count outside limits")
    return n
def day(s):
    if not isinstance(s,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",s):raise ValueError("invalid date")
    return datetime.date.fromisoformat(s)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def evaluate(x):
    exact(x,"as_of rules baseline current exceptions")
    asof=day(x["as_of"])
    def index(rows,keys):
        if not isinstance(rows,list) or len(rows)>20000:raise ValueError("invalid row count")
        out={}
        for r in rows:
            exact(r,keys);k=ident(r["cohort"]),ident(r["category"])
            if k in out:raise ValueError("duplicate cohort/category")
            out[k]=r
        return out
    rules=index(x["rules"],"cohort category owner max_drop_bp minimum_requests")
    old=index(x["baseline"],"cohort category requests blocked")
    new=index(x["current"],"cohort category requests blocked")
    exc=index(x["exceptions"],"cohort category expires approval")
    if not rules or (old.keys()|new.keys()|exc.keys())-rules.keys():raise ValueError("no rules or unapproved scope")
    for r in (*old.values(),*new.values()):number(r["blocked"],0,number(r["requests"],0,10**12))
    for r in exc.values():day(r["expires"]);ident(r["approval"])
    findings=[]
    for k,r in sorted(rules.items()):
        owner=ident(r["owner"]);limit=number(r["max_drop_bp"],0,10000);minimum=number(r["minimum_requests"],1,10**12)
        p,q=old.get(k),new.get(k)
        if p is None or q is None:state="missing_counts"
        elif min(p["requests"],q["requests"])<minimum:state="insufficient_requests"
        elif (p["blocked"]*q["requests"]-q["blocked"]*p["requests"])*10000>limit*p["requests"]*q["requests"]:
            receipt=exc.get(k)
            state="exception_active" if receipt and day(receipt["expires"])>=asof else "exception_expired" if receipt else "decline"
        else:state="within_tolerance"
        findings.append(dict(cohort=k[0],category=k[1],owner=owner,state=state))
    return {"schema":"filter-drift/v1","findings":findings,"accepted":all(r["state"] in ("exception_active","within_tolerance") for r in findings)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().review.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=evaluate(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2))
        return int(not o["accepted"])
    except (OSError,ValueError,RecursionError) as e:print("FilterDrift: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
