# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Validate chronological independence and timing in a saved abuse appeal docket."""
import argparse,json,re,sys
from datetime import date,timedelta
from pathlib import Path

def field(x,p,message):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(message)
    return x
def token(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque ID")
def day(x):return date.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def shape(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):raise ValueError("invalid docket fields")

def audit(d):
    shape(d,"as_of appeal_days cases")
    now=day(d["as_of"]); span=d["appeal_days"]; records=d["cases"]
    if type(span) is not int or not 1<=span<=365:raise ValueError("appeal_days must be 1–365")
    if not isinstance(records,list) or not 1<=len(records)<=25000:raise ValueError("provide 1–25000 cases")
    out={}
    for x in records:
        shape(x,"case first_actor decided appealed review")
        cid,actor=token(x["case"]),token(x["first_actor"])
        dec=day(x["decided"])
        if cid in out or dec>now:raise ValueError("duplicate case or future decision")
        app=x["appealed"]; rev=x["review"]; outcome={"case":cid,"findings":[]}
        if app is None:
            if rev is not None:raise ValueError("review without an appeal")
            outcome["state"]="no_appeal"
        else:
            app=day(app)
            if not dec<=app<=now:raise ValueError("appeal outside prior decision and as_of")
            deadline=app+timedelta(days=span)
            outcome["deadline"]=deadline.isoformat()
            if rev is None:
                outcome["state"]="pending"
                if now>deadline:outcome["findings"].append("overdue")
            else:
                shape(rev,"actor date result")
                review=day(rev["date"]); other=token(rev["actor"])
                if not app<=review<=now or rev["result"] not in ("upheld","reversed","remanded"):
                    raise ValueError("invalid review receipt")
                outcome.update(state="reviewed",result=rev["result"])
                if actor==other:outcome["findings"].append("nonindependent_reviewer")
                if review>deadline:outcome["findings"].append("late_review")
        out[cid]=outcome
    results=[out[k] for k in sorted(out)]
    return {"as_of":d["as_of"],"cases":results,"needs_review":sum(bool(r["findings"]) for r in results)}

def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d

def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as file: raw=file.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        out=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,OverflowError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(bool(out["needs_review"]))
if __name__=="__main__":sys.exit(main())
