# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare saved stable asset IDs and ownership claims across inventories."""
import argparse,json,re,sys
from collections import defaultdict
from pathlib import Path

def token(s):
    if not isinstance(s,str) or not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,80}",s):raise ValueError("invalid opaque identifier")
    return s
def shape(row,names):
    if not isinstance(row,dict) or set(row)!=set(names.split()):raise ValueError("unexpected fields")
def audit(d):
    shape(d,"sources"); src=d["sources"]
    if not isinstance(src,list) or not 2<=len(src)<=50:raise ValueError("provide 2–50 comparable inventories")
    names=set(); assets=defaultdict(dict); count=0
    for inventory in src:
        shape(inventory,"source assets"); name=token(inventory["source"]); rows=inventory["assets"]
        if name in names or not isinstance(rows,list):raise ValueError("duplicate source or invalid asset array")
        names.add(name); count+=len(rows)
        if count>100000:raise ValueError("more than 100000 asset rows")
        for r in rows:
            shape(r,"id owner"); aid=token(r["id"]); owner=r["owner"]
            if owner is not None:token(owner)
            a=assets[aid]
            if name not in a:a[name]=[]
            a[name].append(owner)
    if not assets:raise ValueError("no records to reconcile")
    queue=[]; clear=0
    for aid,claims in sorted(assets.items()):
        missing=sorted(names-claims.keys())
        duplicates=sorted(n for n,x in claims.items() if len(x)>1)
        blank=sorted(n for n,x in claims.items() if None in x)
        unique={o for xs in claims.values() for o in xs if o is not None}
        if missing or duplicates or blank or len(unique)!=1:
            queue.append(dict(id=aid,missing_sources=missing,duplicate_sources=duplicates,blank_owner_sources=blank,conflicting_owners=sorted(unique) if len(unique)>1 else []))
        else:clear+=1
    return dict(source_count=len(names),asset_count=len(assets),matched_count=clear,findings=queue)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON field")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(bool(r["findings"]))
if __name__=="__main__":sys.exit(main())
