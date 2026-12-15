# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Normalize administrative database audit metadata and flag coverage gaps."""
import argparse,collections,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
ACTIONS={"read","write","schema_change"}
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected export fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}",x):raise ValueError("invalid opaque label")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def bounded(x,n):
    if not isinstance(x,list) or len(x)>n:raise ValueError("invalid list size")
    return x
def review(x):
    fields(x,"required exports")
    expected={}
    for r in bounded(x["required"],12000):
        fields(r,"database action minimum")
        key=ident(r["database"]),ident(r["action"]);v=r["minimum"]
        if key in expected or key[1] not in ACTIONS or type(v) is not int or not 1<=v<=100000:
            raise ValueError("invalid or duplicate requirement")
        expected[key]=v
    if not expected:raise ValueError("required coverage is empty")
    counts=collections.Counter();seen=set(); repeated=0; unknown=0
    for e in bounded(x["exports"],100000):
        if not isinstance(e,dict):raise ValueError("invalid export record")
        if e.get("format")=="admin-v1":
            fields(e,"format database action receipt")
            db,action,receipt=map(ident,(e["database"],e["action"],e["receipt"]))
        elif e.get("format")=="normalized-v2":
            fields(e,"format scope code event_id")
            db,receipt=map(ident,(e["scope"],e["event_id"]))
            code=ident(e["code"]);action={"R":"read","W":"write","S":"schema_change"}.get(code)
        else:raise ValueError("unrecognized export format")
        if action not in ACTIONS:raise ValueError("unknown audit action")
        if (db,receipt) in seen:
            repeated+=1;continue
        seen.add((db,receipt))
        if (db,action) not in expected:unknown+=1;continue
        counts[db,action]+=1
    rows=[dict(database=k[0],action=k[1],required=expected[k],observed=counts[k],met=counts[k]>=expected[k]) for k in sorted(expected)]
    return dict(schema="audit-shape/v1",coverage=rows,duplicates=repeated,unplanned=unknown,
                accepted=not(repeated or unknown) and all(r["met"] for r in rows))
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("export",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().export.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("export too large")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(not o["accepted"])
    except (ValueError,OSError,RecursionError) as e:print("AuditShape: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
