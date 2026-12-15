# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Generate an offline follow-up queue for assigned awareness training."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def syntax(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def day(x):return date.fromisoformat(syntax(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def token(x):return syntax(x,r"[a-zA-Z0-9_.:-]{1,80}","invalid opaque ID")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected record fields")
def rows(x):
    if not isinstance(x,list) or len(x)>25000:raise ValueError("expected bounded record array")
    return x
def audit(d):
    shape(d,"as_of cohorts roster receipts")
    now=day(d["as_of"]); cohorts=d["cohorts"]
    if not isinstance(cohorts,dict) or not 1<=len(cohorts)<=1000:raise ValueError("expected 1–1000 cohorts")
    for cohort,modules in cohorts.items():
        token(cohort)
        if not isinstance(modules,dict) or not 1<=len(modules)<=100:raise ValueError("expected 1–100 modules")
        for module,r in modules.items():
            token(module);shape(r,"rev due coaching");token(r["rev"]);day(r["due"])
            if type(r["coaching"]) is not bool:raise ValueError("coaching must be boolean")
    roster={}
    for x in rows(d["roster"]):
        shape(x,"person cohort"); person=token(x["person"]); cohort=token(x["cohort"])
        if person in roster or cohort not in cohorts:raise ValueError("duplicate person or unknown cohort")
        roster[person]=cohort
    if not roster or sum(len(cohorts[g]) for g in roster.values())>250000:raise ValueError("invalid roster size")
    receipts={}
    for x in rows(d["receipts"]):
        shape(x,"person module rev completed coached")
        person=token(x["person"]);module=token(x["module"]);k=(person,module)
        if person not in roster or module not in cohorts[roster[person]] or k in receipts:raise ValueError("duplicate or unassigned receipt")
        token(x["rev"]); completed=day(x["completed"])
        if completed>now or (x["coached"] is not None and not completed<=day(x["coached"])<=now):
            raise ValueError("invalid receipt chronology")
        receipts[k]=x
    open_count=complete_count=0; queue=[]
    for person,cohort in sorted(roster.items()):
        for module,r in sorted(cohorts[cohort].items()):
            receipt=receipts.get((person,module));due=day(r["due"]); reasons=[]
            if receipt is None or receipt["rev"]!=r["rev"]:
                if now>due:reasons.append("overdue" if receipt is None else "overdue_revision")
                else:open_count+=1
            else:
                if day(receipt["completed"])>due:reasons.append("late_completion")
                if r["coaching"] and receipt["coached"] is None:reasons.append("missing_coaching")
                if not reasons:complete_count+=1
            if reasons:queue.append(dict(person=person,cohort=cohort,module=module,required_revision=r["rev"],findings=reasons))
    return dict(as_of=d["as_of"],open_count=open_count,complete_count=complete_count,follow_up=queue)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as stream:raw=stream.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(bool(r["follow_up"]))
if __name__=="__main__":sys.exit(main())
