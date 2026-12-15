# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Plan defensive acquisition integration waves from a locally approved evidence ledger."""
import argparse,hashlib,hmac,json,re,sys,heapq
from datetime import date
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid date")
    return date.fromisoformat(x)
def shape(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def index(seq,fields):
    if not isinstance(seq,list) or len(seq)>10000:raise ValueError("invalid task array")
    out={}
    for row in seq:
        shape(row,fields);k=word(row["task"])
        if k in out:raise ValueError("duplicate task")
        out[k]=row
    return out
def review(p,e,t):
    shape(p,"schema program revision tasks")
    shape(e,"schema program revision reviews")
    expected=(word(p["program"]),word(p["revision"]))
    if p["schema"]!="nullify.integration.plan/v1" or e["schema"]!="nullify.integration.evidence/v1" or (word(e["program"]),word(e["revision"]))!=expected:raise ValueError("wrong integration scope")
    tasks=index(p["tasks"],"task owner depends_on max_age")
    ev=index(e["reviews"],"task reviewer date result receipt")
    if not tasks or not ev.keys()<=tasks.keys():raise ValueError("missing tasks or foreign evidence")
    parents={};children={k:[] for k in tasks}
    for k,r in tasks.items():
        word(r["owner"]); d=r["depends_on"];age=r["max_age"]
        if not isinstance(d,list) or len(d)>100 or type(age) is not int or not 0<=age<=365:raise ValueError("invalid task rules")
        dep={word(i) for i in d}
        if len(dep)!=len(d) or not dep<=tasks.keys() or k in dep:raise ValueError("unknown, duplicate or self dependency")
        parents[k]=dep
        for a in dep:children[a].append(k)
    for x in ev.values():
        word(x["reviewer"]);word(x["receipt"])
        if day(x["date"])>t or x["result"] not in ("accepted","needs_work"):raise ValueError("future or invalid evidentiary decision")
    degree={k:len(v) for k,v in parents.items()};ready=[k for k,n in degree.items() if n==0];heapq.heapify(ready)
    result={}
    while ready:
        k=heapq.heappop(ready)
        r=tasks[k];x=ev.get(k);why=[]
        if x is None:why.append("missing_review")
        else:
            if x["reviewer"]==r["owner"]:why.append("owner_review_not_independent")
            if (t-day(x["date"])).days>r["max_age"]:why.append("stale_review")
            if x["result"]!="accepted":why.append("open_findings")
        blocked=sorted(p for p in parents[k] if result[p]["wave"] is None)
        if blocked:why.append("prerequisite_held")
        step=None if why else 1+max((result[p]["wave"] for p in parents[k]),default=0)
        result[k]=dict(task=k,owner=r["owner"],wave=step,findings=why,held_prerequisites=blocked)
        for child in children[k]:
            degree[child]-=1
            if degree[child]==0:heapq.heappush(ready,child)
    if len(result)!=len(tasks):raise ValueError("cyclic integration prerequisites")
    return dict(program=expected[0],revision=expected[1],ready=all(x["wave"] is not None for x in result.values()),tasks=[result[k] for k in sorted(result)])
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(f):
    with f.open("rb") as h:b=h.read(4194305)
    if len(b)>4194304:raise ValueError("input exceeds limit")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("plan",type=Path);a.add_argument("evidence",type=Path)
    a.add_argument("--sha256",required=True);a.add_argument("--as-of",required=True);q=a.parse_args()
    try:
        b=read(q.plan)
        if not re.fullmatch(r"[a-f0-9]{64}",q.sha256) or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),q.sha256):raise ValueError("plan pin mismatch")
        out=review(parse(b),parse(read(q.evidence)),day(q.as_of))
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
