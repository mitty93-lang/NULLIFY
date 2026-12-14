# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare approved dependency provenance against saved release evidence."""
import argparse,datetime,json,re,sys,hashlib
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def exact(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}",x):raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("invalid date")
    return datetime.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def index(rows,fields):
    if not isinstance(rows,list) or len(rows)>20000:raise ValueError("invalid record list")
    out={}
    for r in rows:
        exact(r,fields);key=ident(r["name"])
        if key in out:raise ValueError("duplicate package")
        for k in ("version","source","owner","receipt"):
            if k in r:ident(r[k])
        if "digest" in r and (not isinstance(r["digest"],str) or not re.fullmatch(r"[a-f0-9]{64}",r["digest"])):
            raise ValueError("invalid SHA-256")
        if "expires" in r:day(r["expires"])
        out[key]=r
    return out
def check(x):
    exact(x,"as_of approved evidence mitigations")
    at=day(x["as_of"])
    approved=index(x["approved"],"name version digest source owner")
    evidence=index(x["evidence"],"name version digest source")
    mitigations=index(x["mitigations"],"name version digest owner expires receipt")
    if not approved or mitigations.keys()-approved.keys():raise ValueError("empty plan or unknown mitigation")
    rows=[]
    for key in sorted(approved.keys()|evidence.keys()):
        p,r,m=approved.get(key),evidence.get(key),mitigations.get(key)
        if p is None:status="unapproved_dependency"
        elif r is None:status="missing_dependency"
        elif p["source"]!=r["source"]:status="source_mismatch"
        elif (p["version"],p["digest"])==(r["version"],r["digest"]):status="pinned"
        elif m and (m["version"],m["digest"],m["owner"])==(r["version"],r["digest"],p["owner"]) and day(m["expires"])>=at:
            status="approved_mitigation"
        else:status="pin_mismatch"
        rows.append(dict(name=key,owner=p["owner"] if p else None,status=status,
                         receipt=m["receipt"] if status=="approved_mitigation" else None))
    return dict(schema="dep-origin/v1",checks=rows,accepted=all(r["status"] in ("pinned","approved_mitigation") for r in rows))
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().review.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=check(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True));return int(not o["accepted"])
    except (ValueError,OSError,RecursionError) as e:print("DepOrigin: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
