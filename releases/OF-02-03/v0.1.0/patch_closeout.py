# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile offline patch and rollback records against approved maintenance windows."""
import argparse,json,re,sys,hashlib
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def index(xs,keys,times,nullable=()):
    if not isinstance(xs,list) or len(xs)>30000:raise ValueError("invalid record list")
    out={}
    for r in xs:
        if not isinstance(r,dict) or set(r)!=set(keys.split()):raise ValueError("invalid fields")
        for k,v in r.items():
            if v is None and k in nullable:continue
            if k in times:
                if type(v) is not int or not 0<=v<=4102444800:raise ValueError("invalid UTC epoch seconds")
            elif not isinstance(v,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",v):raise ValueError("invalid opaque reference")
        if r["item"] in out:raise ValueError("duplicate item")
        out[r["item"]]=r
    return out
def check(x):
    if not isinstance(x,dict) or set(x)!={"plan","outcomes"}:raise ValueError("invalid batch")
    plan=index(x["plan"],"item original target window_start window_end rollback_deadline",("window_start","window_end","rollback_deadline"))
    got=index(x["outcomes"],"item completed observed postcheck rollback_at rollback_version rollback_postcheck",("completed","rollback_at"),("rollback_at","rollback_version","rollback_postcheck"))
    if not plan or got.keys()-plan.keys():raise ValueError("empty plan or unapproved outcome")
    rows=[]
    for k,p in sorted(plan.items()):
        if p["original"]==p["target"] or not p["window_start"]<=p["window_end"]<=p["rollback_deadline"]:raise ValueError("invalid window or target")
        r=got.get(k)
        if r is None:state="missing"
        else:
            if r["postcheck"] not in ("pass","fail") or r["rollback_postcheck"] not in (None,"pass","fail"):raise ValueError("invalid postcheck")
            rb=[r[z] is not None for z in ("rollback_at","rollback_version","rollback_postcheck")]
            if any(rb) and not all(rb):raise ValueError("incomplete rollback receipt")
            if not p["window_start"]<=r["completed"]<=p["window_end"]:state="outside_window"
            elif r["postcheck"]=="pass":state="patched" if r["observed"]==p["target"] and not any(rb) else "inconsistent_success"
            elif all(rb) and r["completed"]<=r["rollback_at"]<=p["rollback_deadline"] and r["rollback_version"]==p["original"] and r["rollback_postcheck"]=="pass":state="rollback_verified"
            else:state="rollback_unverified"
        rows.append({"item":k,"state":state})
    return {"schema":"patch-closeout/v1","outcomes":rows,"held":sum(r["state"] not in ("patched","rollback_verified") for r in rows)}
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("batch",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().batch.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=check(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (ValueError,OSError,RecursionError) as e:print("PatchCloseout: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
