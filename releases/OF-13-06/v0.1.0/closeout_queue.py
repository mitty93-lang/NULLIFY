# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Build a remediation evidence follow-up queue without contacting trackers."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def word(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque identifier")
def day(x):return date.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(rows,fields):
    if not isinstance(rows,list) or len(rows)>30000:raise ValueError("expected bounded record array")
    data={}
    for r in rows:
        shape(r,fields); k=word(r["id"])
        if k in data:raise ValueError("duplicate ticket reference")
        data[k]=r
    return data
def audit(x):
    shape(x,"as_of tickets checks"); now=day(x["as_of"])
    tickets=index(x["tickets"],"id owner due state revision changed")
    checks=index(x["checks"],"id reviewer revision checked passed receipt")
    if not tickets or not checks.keys()<=tickets.keys():raise ValueError("empty roster or unknown check")
    for t in tickets.values():
        word(t["owner"]);word(t["revision"]);day(t["due"])
        if t["state"] not in ("open","closed") or day(t["changed"])>now:raise ValueError("invalid ticket state or future change")
    for c in checks.values():
        word(c["reviewer"]);word(c["revision"]);word(c["receipt"])
        if day(c["checked"])>now or type(c["passed"]) is not bool:raise ValueError("future or invalid check")
    lines=[]
    for tid,t in sorted(tickets.items()):
        c=checks.get(tid); findings=[]
        if t["state"]=="open":
            if day(t["due"])<now:findings.append("open_overdue")
        elif c is None:findings.append("closure_without_check")
        else:
            if c["reviewer"]==t["owner"]:findings.append("self_review")
            if c["revision"]!=t["revision"]:findings.append("wrong_revision")
            if day(c["checked"])<day(t["changed"]):findings.append("review_before_change")
            if not c["passed"]:findings.append("failed_review")
        row=dict(id=tid,owner=t["owner"],state=t["state"],findings=findings)
        if c:row["receipt"]=c["receipt"]
        lines.append(row)
    return dict(as_of=x["as_of"],tickets=lines,actionable=sum(bool(r["findings"]) for r in lines))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(bool(r["actionable"]))
if __name__=="__main__":sys.exit(main())
