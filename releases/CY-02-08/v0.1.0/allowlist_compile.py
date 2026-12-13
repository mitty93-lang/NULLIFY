# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Compile exact application allowlist rules from approvals and inventory exports."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

CREDIT = ("NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
LIMIT = 4 * 1024 * 1024
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", re.ASCII)
DIGEST = re.compile(r"[0-9a-fA-F]{64}")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
IDENT = ("scope","app","version","owner","sha256")


def exact(obj, fields):
    if not isinstance(obj,dict) or obj.keys()!=fields:
        raise ValueError("unexpected or missing fields")


def opaque(x):
    if not isinstance(x,str) or not TOKEN.fullmatch(x):
        raise ValueError("expected an opaque identifier")
    return x


def day(x):
    if not isinstance(x,str) or not DATE.fullmatch(x):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(x)


def name(row):
    value=tuple(opaque(row[k]) for k in IDENT[:-1])
    sha=row["sha256"]
    if not isinstance(sha,str) or not DIGEST.fullmatch(sha):
        raise ValueError("expected an exact SHA-256 digest")
    return (*value,sha.lower())


def records(obj, schema):
    exact(obj,{"schema","records"})
    rows=obj["records"]
    if obj["schema"]!=schema or not isinstance(rows,list) or len(rows)>20000:
        raise ValueError("expected the indicated schema and at most 20,000 rows")
    return rows


def compile_rules(approved, seen, as_of):
    cutoff=day(as_of)
    decisions={}
    ids=set()
    for row in records(approved,"nullify.allowlist-approvals.v1"):
        exact(row,set(IDENT)|{"approval_id","valid_from","valid_through"})
        k=name(row)
        aid=opaque(row["approval_id"])
        if aid in ids or k in decisions:
            raise ValueError("duplicate approval identity")
        ids.add(aid)
        start,end=day(row["valid_from"]),day(row["valid_through"])
        if end<start:
            raise ValueError("approval date range is reversed")
        decisions[k]=(start,end,aid)
    observations={}
    obs_ids=set()
    active_digests={}
    for row in records(seen,"nullify.allowlist-inventory.v1"):
        exact(row,set(IDENT)|{"observation_id"})
        k=name(row)
        oid=opaque(row["observation_id"])
        if oid in obs_ids:
            raise ValueError("duplicate observation ID")
        obs_ids.add(oid)
        observations.setdefault(k,[]).append(oid)
        active_digests.setdefault(k[:-1],set()).add(k[-1])
    rules=[]
    review=[]
    for k,oids in sorted(observations.items()):
        details={**dict(zip(IDENT,k)),"observation_ids":sorted(oids)}
        decision=decisions.get(k)
        if len(active_digests[k[:-1]])>1:reason="multiple_observed_digests"
        elif decision is None:reason="unapproved_digest_or_scope"
        elif cutoff<decision[0]:reason="approval_not_yet_valid"
        elif cutoff>decision[1]:reason="approval_expired"
        else:
            rules.append({**details,"approval_id":decision[2],"valid_through":decision[1].isoformat()})
            continue
        review.append({**details,"reason":reason})
    return {"schema":"nullify.scoped-allowlist.v1","as_of":as_of,"rules":rules,"review":review,
            "unobserved_approval_ids":sorted(v[2] for k,v in decisions.items() if k not in observations)}


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON key")
        out[k]=v
    return out


def read(path):
    if not path.is_file():raise ValueError("expected a regular file")
    with path.open("rb") as f:raw=f.read(LIMIT+1)
    if len(raw)>LIMIT:raise ValueError("file exceeds 4 MiB")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique),hashlib.sha256(raw).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("approvals",type=Path);p.add_argument("inventory",type=Path);p.add_argument("--as-of",required=True)
    a=p.parse_args()
    try:
        ap,ha=read(a.approvals);obs,ho=read(a.inventory)
        r=compile_rules(ap,obs,a.as_of)
        r["input_sha256"]={"approvals":ha,"inventory":ho}
    except (OSError,ValueError,RecursionError) as e:
        print(f"NULLIFY: {type(e).__name__}: {e}",file=sys.stderr);return 2
    print(CREDIT,file=sys.stderr)
    print(json.dumps(r,indent=2))
    return 0


if __name__=="__main__":raise SystemExit(main())
