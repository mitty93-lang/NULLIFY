# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Compare approved and exported effective zone permissions offline."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT=8*1024*1024
ZONE=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")


def unique(pairs):
    result={}
    for key,val in pairs:
        if key in result:
            raise ValueError("duplicate JSON property")
        result[key]=val
    return result


def load(path):
    if not path.is_file():
        raise ValueError("input must be a regular file")
    with path.open("rb") as stream:
        raw=stream.read(LIMIT+1)
    if len(raw)>LIMIT:
        raise ValueError("input exceeds 8 MiB")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique)


def normalized(doc):
    if not isinstance(doc,dict) or set(doc)!={"schema","effective_allows"} or doc["schema"]!="nullify.zone-permissions.v1":
        raise ValueError("unsupported permission export schema")
    rows=doc["effective_allows"]
    if not isinstance(rows,list) or len(rows)>25000:
        raise ValueError("effective_allows must contain at most 25000 records")
    grouped=defaultdict(list)
    for row in rows:
        if not isinstance(row,dict) or row.keys()!={"source","destination","protocol","ports"}:
            raise ValueError("invalid permission fields")
        src,dst,proto,ports=(row[k] for k in ("source","destination","protocol","ports"))
        if not all(isinstance(q,str) and ZONE.fullmatch(q) for q in (src,dst)) or proto not in ("tcp","udp"):
            raise ValueError("expected literal zones and a tcp or udp protocol")
        if not isinstance(ports,list) or len(ports)!=2 or any(type(p) is not int for p in ports):
            raise ValueError("expected inclusive port range")
        lo,hi=ports
        if not 1<=lo<=hi<=65535:
            raise ValueError("invalid port range")
        grouped[src,dst,proto].append((lo,hi))
    result={}
    for group,segments in grouped.items():
        merged=[]
        for lo,hi in sorted(segments):
            if merged and lo<=merged[-1][1]+1:
                prev,end=merged[-1]
                merged[-1]=(prev,max(hi,end))
            else:
                merged.append((lo,hi))
        result[group]=merged
    return result


def subtract(lhs,rhs):
    """Difference of two ordered disjoint sets of inclusive intervals."""
    out=[]
    j=0
    for lo,hi in lhs:
        while j<len(rhs) and rhs[j][1]<lo:
            j+=1
        k=j
        cursor=lo
        while k<len(rhs) and rhs[k][0]<=hi:
            a,b=rhs[k]
            if a>cursor:
                out.append((cursor,a-1))
            cursor=max(cursor,b+1)
            if cursor>hi:
                break
            k+=1
        if cursor<=hi:
            out.append((cursor,hi))
        j=k
    return out


def compare(expected,observed):
    approved,compiled=normalized(expected),normalized(observed)
    extra,missing=[],[]
    for group in sorted(approved.keys()|compiled.keys()):
        a,b=approved.get(group,[]),compiled.get(group,[])
        for target,segments in ((extra,subtract(b,a)),(missing,subtract(a,b))):
            for lo,hi in segments:
                target.append(dict(source=group[0],destination=group[1],protocol=group[2],ports=[lo,hi]))
    return {"schema":"nullify.zone-comparison.v1","matches":not (extra or missing),
            "unexpected_permissions":extra,"missing_permissions":missing}


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--approved",type=Path,required=True)
    p.add_argument("--export",type=Path,required=True)
    args=p.parse_args(argv)
    try:
        result=compare(load(args.approved),load(args.export))
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print(f"comparison error: {e}",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0 if result["matches"] else 1


if __name__=="__main__":
    sys.exit(main())
