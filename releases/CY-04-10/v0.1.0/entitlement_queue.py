# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Generate a review queue from approved roles and an effective entitlement export."""
import argparse
import csv
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

CREDIT = ("Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
MAX_BYTES = 8 * 1024 * 1024
MAX_BINDINGS = 250_000
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/-]{0,127}")
INPUT = ("principal","resource","permission")
OUTPUT = (*INPUT,"review")


def read_text(path):
    if not path.is_file():
        raise ValueError("input must be a regular file")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("input exceeds 8 MiB")
    return data.decode("utf-8-sig")


def pairs(items):
    result = {}
    for k,v in items:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def identifier(s):
    if not isinstance(s,str) or TOKEN.fullmatch(s) is None:
        raise ValueError("invalid name or identifier")
    return s


def grants(items):
    if not isinstance(items,list):
        raise ValueError("role permissions must be an array")
    out = set()
    for p in items:
        if not isinstance(p,list) or len(p)!=2:
            raise ValueError("role permission needs resource and permission")
        out.add(tuple(identifier(v) for v in p))
    if len(out)!=len(items):
        raise ValueError("duplicate permission in role")
    return out


def baseline(raw):
    d=json.loads(raw,object_pairs_hook=pairs)
    if (not isinstance(d,dict) or d.keys()!={"roles","principals"}
            or not isinstance(d["roles"],dict) or not isinstance(d["principals"],dict)
            or not d["principals"]):
        raise ValueError("expected roles and a nonempty principals roster")
    roles={identifier(k):grants(v) for k,v in d["roles"].items()}
    roster={}
    expanded=0
    for person,value in d["principals"].items():
        name=identifier(person)
        if not isinstance(value,list):
            raise ValueError("principal roles must be an array")
        names={identifier(r) for r in value}
        if len(names)!=len(value) or not names<=roles.keys():
            raise ValueError("duplicate or unknown assigned role")
        expanded+=sum(len(roles[r]) for r in names)
        if expanded>MAX_BINDINGS:
            raise ValueError("too many expanded role bindings")
        roster[name]=set().union(*(roles[r] for r in names))
    return roster


def observed(raw):
    stream=csv.reader(io.StringIO(raw,newline=""),strict=True)
    if tuple(next(stream,[]))!=INPUT:
        raise ValueError("expected principal,resource,permission CSV header")
    out=defaultdict(set)
    for row in stream:
        if len(row)!=3:
            raise ValueError("malformed entitlement CSV row")
        p,r,a=map(identifier,row)
        out[p].add((r,a))
    return out


def make_queue(expected,current):
    for principal in sorted(expected.keys()|current.keys()):
        observed_set=current.get(principal,set())
        if principal not in expected:
            for r,a in sorted(observed_set):
                yield principal,r,a,"investigate_unmapped_principal"
            continue
        wanted=expected[principal]
        for r,a in sorted(observed_set-wanted):
            yield principal,r,a,"review_unexpected_access"
        for r,a in sorted(wanted-observed_set):
            yield principal,r,a,"review_missing_access"


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline",type=Path)
    p.add_argument("entitlements",type=Path)
    ns=p.parse_args()
    try:
        want=baseline(read_text(ns.baseline))
        current=observed(read_text(ns.entitlements))
    except (OSError,ValueError,RecursionError,csv.Error) as exc:
        print("entitlement queue:",exc,file=sys.stderr)
        return 2
    rows=csv.writer(sys.stdout,lineterminator="\n")
    rows.writerow(OUTPUT)
    rows.writerows(make_queue(want,current))
    return 0


if __name__=="__main__":
    sys.exit(main())
