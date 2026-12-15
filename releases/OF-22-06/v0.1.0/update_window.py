# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare planned communications windows to approved-revision delivery receipts."""
import argparse,json,re,sys
from datetime import datetime
from pathlib import Path

def syntax(s,p,m):
    if not isinstance(s,str) or not re.fullmatch(p,s):raise ValueError(m)
    return s
def word(s):return syntax(s,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque ID")
def stamp(s):return datetime.fromisoformat(syntax(s,r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z","invalid UTC minute")[:-1]+"+00:00")
def shape(d,n):
    if not isinstance(d,dict) or set(d)!=set(n.split()):raise ValueError("unexpected record fields")
def index(rows,n):
    if not isinstance(rows,list) or len(rows)>25000:raise ValueError("expected bounded record array")
    out={}
    for d in rows:
        shape(d,n);w=word(d["window"])
        if w in out:raise ValueError("duplicate window")
        out[w]=d
    return out
def audit(x):
    shape(x,"as_of windows approvals updates"); now=stamp(x["as_of"])
    wins=index(x["windows"],"window audience owner start deadline")
    approvals=index(x["approvals"],"window revision approver at")
    updates=index(x["updates"],"window revision at receipt")
    if not wins:raise ValueError("provide at least one window")
    for group in (approvals,updates):
        for k,r in group.items():
            word(r["revision"])
            if k not in wins or stamp(r["at"])>now:raise ValueError("unknown window or future receipt")
    results=[]
    for k,w in sorted(wins.items()):
        start,end=stamp(w["start"]),stamp(w["deadline"]); word(w["audience"]); word(w["owner"])
        if start>end:raise ValueError("deadline before window")
        a=approvals.get(k);u=updates.get(k);findings=[]
        if a:word(a["approver"])
        if u:
            word(u["receipt"]); at=stamp(u["at"])
            if at<start:findings.append("premature_update")
            if at>end:findings.append("late_update")
            if not a:findings.append("missing_approval")
            else:
                if a["approver"]!=w["owner"]:findings.append("wrong_approver")
                if a["revision"]!=u["revision"]:findings.append("wrong_revision")
                if stamp(a["at"])>at:findings.append("approval_after_update")
            state="received"
        elif now>end:findings.append("missed_update");state="missed"
        elif now<start:state="scheduled"
        else:state="open"
        row=dict(window=k,audience=w["audience"],deadline=w["deadline"],state=state,findings=findings)
        if u:row["receipt"]=u["receipt"]
        results.append(row)
    return dict(as_of=x["as_of"],results=results,needs_review=sum(bool(r["findings"]) for r in results))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        out=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(bool(out["needs_review"]))
if __name__=="__main__":sys.exit(main())
