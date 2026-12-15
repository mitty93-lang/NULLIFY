# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile model approval candidates with saved review evidence."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path
def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def token(x):return field(x,r"[a-zA-Z0-9_.:-]{1,80}","invalid opaque ID")
def day(x):return date.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","invalid date"))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def rows(x,limit):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("expected bounded array")
    return x
def audit(d):
    shape(d,"as_of models evidence");now=day(d["as_of"])
    models={}
    for x in rows(d["models"],2500):
        shape(x,"model revision sponsor checks");name=token(x["model"])
        token(x["revision"]);token(x["sponsor"])
        checks=[token(k) for k in rows(x["checks"],100)]
        if not checks or len(set(checks))!=len(checks) or name in models:raise ValueError("duplicate model or empty/duplicate check")
        models[name]=(x,set(checks))
    if not models:raise ValueError("no model candidates")
    events={}
    for x in rows(d["evidence"],25000):
        shape(x,"model revision check reviewer result expires receipt")
        model=token(x["model"]);check=token(x["check"]);token(x["revision"]);token(x["reviewer"]);token(x["receipt"]);day(x["expires"])
        k=(model,check)
        if model not in models or check not in models[model][1] or k in events or x["result"] not in ("pass","fail","pending"):
            raise ValueError("unexpected, duplicate or malformed evidence")
        events[k]=x
    out=[]
    for name,(m,checks) in sorted(models.items()):
        report=[]
        for check in sorted(checks):
            e=events.get((name,check)); findings=[]
            if not e:findings.append("missing")
            else:
                if e["revision"]!=m["revision"]:findings.append("wrong_revision")
                if e["reviewer"]==m["sponsor"]:findings.append("nonindependent_review")
                if day(e["expires"])<=now:findings.append("expired")
                if e["result"]!="pass":findings.append(e["result"])
            row=dict(check=check,findings=findings)
            if e:row["receipt"]=e["receipt"]
            report.append(row)
        out.append(dict(model=name,revision=m["revision"],ready=not any(r["findings"] for r in report),checks=report))
    return dict(as_of=d["as_of"],models=out,blocked=sum(not m["ready"] for m in out))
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
        out=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(bool(out["blocked"]))
if __name__=="__main__":sys.exit(main())
