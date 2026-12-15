# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Assemble a review-only coordinated advisory from independent scope decisions."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path
TYPES={"availability","recovery","integrity","service_update"}
SEVERITY={"informational":0,"low":1,"moderate":2,"high":3}
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def minute(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",x):raise ValueError("invalid UTC date")
    return datetime.fromisoformat(x[:-1]+"+00:00")
def shape(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def index(seq,fields):
    if not isinstance(seq,list) or len(seq)>1000:raise ValueError("invalid sector list")
    out={}
    for r in seq:
        shape(r,fields);k=word(r["sector"])
        if k in out:raise ValueError("duplicate sector")
        out[k]=r
    return out
def review(p,e,now):
    shape(p,"schema advisory revision code embargo_until max_age sectors")
    shape(e,"schema advisory revision decisions")
    if p["schema"]!="nullify.sector.plan/v1" or e["schema"]!="nullify.sector.decisions/v1" or tuple(word(p[x]) for x in ("advisory","revision"))!=tuple(word(e[x]) for x in ("advisory","revision")):raise ValueError("wrong advisory revision")
    age=p["max_age"];embargo=minute(p["embargo_until"])
    if p["code"] not in TYPES or type(age) is not int or not 1<=age<=10080:raise ValueError("invalid code or freshness period")
    plan=index(p["sectors"],"sector liaison jurisdiction")
    decisions=index(e["decisions"],"sector liaison at decision severity receipt")
    if not plan or not decisions.keys()<=plan.keys():raise ValueError("invalid or out-of-scope sector coverage")
    for r in plan.values():
        word(r["liaison"]);word(r["jurisdiction"])
    receipts=set()
    for r in decisions.values():
        rid=word(r["receipt"]);word(r["liaison"])
        if rid in receipts or minute(r["at"])>now or r["decision"] not in ("approve","hold","withdraw") or r["severity"] not in SEVERITY:
            raise ValueError("duplicate receipt or invalid evidence")
        receipts.add(rid)
    pending=[];ratings=[]
    for k,s in sorted(plan.items()):
        r=decisions.get(k);why=[]
        if not r:why.append("no_decision")
        else:
            if r["liaison"]!=s["liaison"]:why.append("wrong_liaison")
            if now-minute(r["at"])>timedelta(minutes=age):why.append("stale_decision")
            if r["decision"]!="approve":why.append(r["decision"])
            if not why:ratings.append(r["severity"])
        if why:pending.append(dict(sector=k,findings=why))
    eligible=not pending and now>=embargo
    output=dict(advisory=p["advisory"],revision=p["revision"],pending=pending,embargo_open=now>=embargo,ready_for_human_review=eligible)
    if eligible:output["advisory_candidate"]=dict(type=p["code"],severity=max(ratings,key=SEVERITY.__getitem__),coordinated_sectors=len(plan))
    return output
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(1048577)
    if len(b)>1048576:raise ValueError("oversize")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument("plan",type=Path);q.add_argument("decisions",type=Path);q.add_argument("--sha256",required=True);q.add_argument("--as-of",required=True);a=q.parse_args()
    try:
        b=read(a.plan)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),a.sha256):raise ValueError("plan pin mismatch")
        r=review(parse(b),parse(read(a.decisions)),minute(a.as_of))
    except (OSError,ValueError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(not r["ready_for_human_review"])
if __name__=="__main__":sys.exit(main())
