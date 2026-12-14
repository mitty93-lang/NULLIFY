"""Evaluate endpoint baseline rollout readiness from approved saved exports."""
import argparse,datetime,hashlib,json,re,sys
from pathlib import Path
def fields(o,keys):
    if not isinstance(o,dict) or set(o)!=set(keys.split()):raise ValueError("unexpected fields")
def ident(s):
    if not isinstance(s,str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}",s):raise ValueError("invalid reference")
    return s
def day(s):
    if not isinstance(s,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",s):raise ValueError("date must use YYYY-MM-DD")
    return datetime.date.fromisoformat(s)
def distinct(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def labels(x,n):
    if not isinstance(x,list) or not 1<=len(x)<=n:raise ValueError("invalid labels list")
    s=set(map(ident,x))
    if len(s)!=len(x):raise ValueError("duplicate label")
    return s
def review(x):
    fields(x,"as_of controls endpoints results exceptions")
    at=day(x["as_of"]); controls=labels(x["controls"],128)
    if not isinstance(x["endpoints"],dict) or not 1<=len(x["endpoints"])<=5000 or len(x["endpoints"])*len(controls)>100000:
        raise ValueError("endpoint matrix too large or empty")
    ep={ident(k):ident(v) for k,v in x["endpoints"].items()}
    def records(rows, keys):
        if not isinstance(rows,list) or len(rows)>100000:raise ValueError("invalid rows")
        d={}
        for r in rows:
            fields(r,keys); k=ident(r["endpoint"]),ident(r["control"])
            if k[0] not in ep or k[1] not in controls or k in d:raise ValueError("unknown or repeated result scope")
            d[k]=r
        return d
    rs=records(x["results"],"endpoint control status evidence")
    es=records(x["exceptions"],"endpoint control expires approval")
    for r in rs.values():
        if r["status"] not in ("pass","fail"):raise ValueError("invalid status")
        ident(r["evidence"])
    for r in es.values():day(r["expires"]);ident(r["approval"])
    report={}
    for node,wave in sorted(ep.items()):
        w=report.setdefault(wave,{"endpoints":0,"passed":0,"excepted":0,"holds":[]})
        w["endpoints"]+=1
        for c in sorted(controls):
            r,e=rs.get((node,c)),es.get((node,c))
            if r and r["status"]=="pass":w["passed"]+=1
            elif r and e and day(e["expires"])>=at:w["excepted"]+=1
            else:w["holds"].append({"endpoint":node,"control":c,"reason":"missing" if not r else "expired_exception" if e else "failed"})
    return {"schema":"baseline-rollout/v1","waves":report,"ready":not any(w["holds"] for w in report.values())}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    p.add_argument("plan",type=Path); a=p.parse_args()
    try:
        with a.plan.open("rb") as f:b=f.read(8*1024*1024+1)
        if len(b)>8*1024*1024:raise ValueError("input too large")
        o=review(json.loads(b.decode(),object_pairs_hook=distinct));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True));return int(not o["ready"])
    except (OSError,ValueError,RecursionError) as e:print("BaselineRollout: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
