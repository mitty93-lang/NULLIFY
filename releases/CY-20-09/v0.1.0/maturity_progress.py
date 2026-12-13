# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Compare evidence-backed maturity observations without imputing missing levels."""
import argparse
from collections import Counter
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

CREDIT = ("NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
TOKEN=re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,95}",re.ASCII)
DAY=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
LIMIT=4*1024*1024


def object_keys(v,keys):
    if not isinstance(v,dict) or v.keys()!=keys:
        raise ValueError("unexpected or missing fields")


def key(v):
    if not isinstance(v,str) or not TOKEN.fullmatch(v):
        raise ValueError("expected an opaque identifier starting with a letter")
    return v


def day(v):
    if not isinstance(v,str) or not DAY.fullmatch(v):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(v).isoformat()


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON key")
        out[k]=v
    return out


def read(p):
    if not p.is_file():raise ValueError("expected a regular input")
    with p.open("rb") as f:b=f.read(LIMIT+1)
    if len(b)>LIMIT:raise ValueError("input exceeds 4 MiB")
    return json.loads(b.decode("utf-8"),object_pairs_hook=unique),hashlib.sha256(b).hexdigest()


def parse(data):
    object_keys(data,{"schema","scale_id","snapshots"})
    scale=key(data["scale_id"])
    snaps=data["snapshots"]
    if data["schema"]!="nullify.maturity-snapshots.v1" or not isinstance(snaps,list) or not 2<=len(snaps)<=24:
        raise ValueError("expected 2 to 24 snapshots")
    out={}
    for snap in snaps:
        object_keys(snap,{"date","controls"})
        on=day(snap["date"]); rows=snap["controls"]
        if on in out:raise ValueError("duplicate snapshot date")
        if not isinstance(rows,list) or len(rows)>5000:raise ValueError("snapshot exceeds 5,000 controls")
        controls={}
        for r in rows:
            object_keys(r,{"id","level","evidence"})
            rid=key(r["id"]); lev=r["level"]; proof=r["evidence"]
            if rid in controls:raise ValueError("duplicate control in snapshot")
            if lev is None:
                if proof is not None:raise ValueError("unrated level requires null evidence")
            elif type(lev) is not int or not 0<=lev<=4:
                raise ValueError("level must be 0 through 4 or null")
            else:
                key(proof)
            controls[rid]=(lev,proof)
        out[on]=controls
    return scale,out


def between(from_date,to_date,old,new):
    matrix=[[0]*5 for _ in range(5)]
    types=Counter({k:0 for k in ("improved","declined","unchanged","not_comparable","added_to_scope","removed_from_scope")})
    details=[]
    for k in sorted(old.keys()|new.keys()):
        before=old.get(k);after=new.get(k)
        x=before[0] if before is not None else None
        y=after[0] if after is not None else None
        if before is None:state="added_to_scope"
        elif after is None:state="removed_from_scope"
        elif x is None or y is None:state="not_comparable"
        else:
            matrix[x][y]+=1
            state="improved" if y>x else "declined" if y<x else "unchanged"
        types[state]+=1
        details.append({"control_id":k,"from_level":x,"to_level":y,"state":state,
                        "from_evidence":before[1] if before is not None else None,
                        "to_evidence":after[1] if after is not None else None})
    matched=sum(sum(row) for row in matrix)
    # Track the denominator explicitly; an empty comparable cohort is never a rate of zero.
    return {"from_date":from_date,"to_date":to_date,"counts":dict(types),
            "comparable_controls":matched,"shared_scope":len(old.keys()&new.keys()),
            "improvement_share":{"numerator":types["improved"],"denominator":matched} if matched else None,
            "transition_matrix":matrix,"changes":details}


def compare(data):
    scale, snaps=parse(data)
    dates=sorted(snaps)
    return {"schema":"nullify.maturity-progression.v1","scale_id":scale,
            "snapshot_counts":[{"date":t,"scope":len(snaps[t]),"rated":sum(v[0] is not None for v in snaps[t].values())} for t in dates],
            "periods":[between(a,b,snaps[a],snaps[b]) for a,b in zip(dates,dates[1:])]}


def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("input",type=Path)
    p.add_argument("--format",choices=("json","csv"),default="json");a=p.parse_args()
    try:
        data,digest=read(a.input);out=compare(data);out["input_sha256"]=digest
    except (OSError,ValueError,RecursionError) as exc:
        print(f"NULLIFY: {type(exc).__name__}: {exc}",file=sys.stderr);return 2
    print(CREDIT,file=sys.stderr)
    if a.format=="json":print(json.dumps(out,indent=2))
    else:
        cols=("from_date","to_date","control_id","from_level","to_level","state","from_evidence","to_evidence")
        w=csv.DictWriter(sys.stdout,fieldnames=cols,lineterminator="\n");w.writeheader()
        for period in out["periods"]:
            for row in period["changes"]:
                w.writerow(dict(from_date=period["from_date"],to_date=period["to_date"],**row))
    return 0

if __name__=="__main__":raise SystemExit(main())
