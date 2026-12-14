# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Gate an approved data protection rollout from saved defensive test receipts."""
import argparse,datetime,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def exact(x,s):
    if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",x):raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("invalid date")
    return datetime.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def index(rows,s):
    if not isinstance(rows,list) or len(rows)>25000:raise ValueError("invalid record list")
    by={}
    for r in rows:
        exact(r,s); k=ident(r["test"])
        if k in by:raise ValueError("duplicate test identifier")
        by[k]=r
    return by
def assess(x):
    exact(x,"policy as_of receipts expected overrides")
    p=ident(x["policy"]);at=day(x["as_of"])
    want=index(x["expected"],"test expected allow_override")
    got=index(x["receipts"],"test policy observed record")
    exc=index(x["overrides"],"test policy expires approval")
    if not want or (got.keys()|exc.keys())-want.keys():raise ValueError("unknown test or empty policy")
    for r in got.values():
        ident(r["policy"]);ident(r["record"])
        if r["observed"] not in ("block","permit"):raise ValueError("invalid observed decision")
    for r in exc.values():ident(r["policy"]);day(r["expires"]);ident(r["approval"])
    report=[]
    for k,w in sorted(want.items()):
        if w["expected"] not in ("block","permit") or type(w["allow_override"]) is not bool:
            raise ValueError("invalid expected decision or override policy")
        r,e=got.get(k),exc.get(k)
        if r is None:state="missing"
        elif r["policy"]!=p:state="wrong_policy_version"
        elif r["observed"]==w["expected"]:state="pass"
        elif e and w["allow_override"] and e["policy"]==p and day(e["expires"])>=at:state="approved_override"
        else:state="mismatch"
        report.append({"test":k,"state":state,"receipt":r["record"] if r else None})
    return {"schema":"transfer-gate/v1","policy":p,"checks":report,
            "ready":all(r["state"] in ("approved_override","pass") for r in report)}
def main():
    q=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);q.add_argument("review",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with q.parse_args().review.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=assess(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True));return int(not o["ready"])
    except (ValueError,OSError,RecursionError) as e:print("TransferGate: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
