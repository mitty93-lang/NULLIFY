# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Classify SaaS configuration drift from saved boolean control evidence."""
import argparse,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid identifier")
    return x
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def map_rows(a,fields_arg):
    if not isinstance(a,list) or len(a)>50000:raise ValueError("invalid row count")
    d={}
    for x in a:
        fields(x,fields_arg)
        k=ident(x["scope"]),ident(x["control"])
        if k in d or type(x["value"]) is not bool:raise ValueError("duplicate scope/control or non-boolean value")
        d[k]=x
    return d
def review(data):
    fields(data,"policy baseline candidate")
    policy=map_rows(data["policy"],"scope control owner value")
    old=map_rows(data["baseline"],"scope control value")
    new=map_rows(data["candidate"],"scope control value")
    if not policy or (old.keys()|new.keys())-policy.keys():raise ValueError("no policy or untracked control")
    out=[]
    for key,p in sorted(policy.items()):
        owner=ident(p["owner"])
        before=old[key]["value"] if key in old else None
        after=new[key]["value"] if key in new else None
        expected=p["value"]
        if after is None:status="missing"
        elif after==expected:status="recovered" if before is not None and before!=expected else "compliant"
        elif before is None:status="unbaselined_drift"
        else:status="persistent_drift" if before!=expected else "new_drift"
        out.append(dict(scope=key[0],control=key[1],owner=owner,status=status))
    queue=sorted([r for r in out if r["status"] not in ("recovered","compliant")],key=lambda x:(x["owner"],x["scope"],x["control"]))
    return dict(schema="posture-rollup/v1",observations=out,owner_queue=queue)
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("register",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().register.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        out=review(json.loads(b.decode(),object_pairs_hook=unique));out["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(out,indent=2,sort_keys=True))
        return int(bool(out["owner_queue"]))
    except (OSError,ValueError,RecursionError) as e:
        print("PostureRollup: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
