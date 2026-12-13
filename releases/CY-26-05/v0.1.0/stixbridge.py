# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""StixBridge: local review export for active, unmarked simple STIX 2.1 indicators."""
import argparse
import csv
import hashlib
import ipaddress
import json
import re
import sys
import uuid
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ATTR = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT=16*1024*1024
PATTERN=re.compile(r"\[\s*(domain-name:value|ipv4-addr:value|ipv6-addr:value|file:hashes\.'SHA-256')\s*=\s*'([^'\\\r\n]{1,253})'\s*\]",re.ASCII)
TIME=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z\Z",re.ASCII)
LABEL=re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z",re.ASCII)
FIELDS=("indicator_id","kind","value","valid_from","valid_until","modified","bundle_sha256")


def timestamp(value):
    if not isinstance(value,str) or not TIME.fullmatch(value):
        raise ValueError("Expected STIX UTC timestamp")
    return datetime.fromisoformat(value[:-1]+"+00:00")


def stix_id(val,kind):
    if not isinstance(val,str) or not val.startswith(kind+"--"):
        return False
    try:
        u=uuid.UUID(val[len(kind)+2:])
    except ValueError:
        return False
    return u.variant==uuid.RFC_4122 and val==kind+"--"+str(u)


def display(t):
    return t.isoformat().replace("+00:00","Z")


def decode(data):
    def object_pairs(items):
        d={}
        for k,v in items:
            if k in d:
                raise ValueError("Duplicate JSON key")
            d[k]=v
        return d
    def constant(_):
        raise ValueError("Non-JSON numeric constant")
    if len(data)>LIMIT:
        raise ValueError("Bundle exceeds 16 MiB")
    doc=json.loads(data.decode("utf-8-sig"),object_pairs_hook=object_pairs,parse_constant=constant)
    if (not isinstance(doc,dict) or doc.get("type")!="bundle" or not stix_id(doc.get("id"),"bundle") or
            not isinstance(doc.get("objects"),list) or len(doc["objects"])>50000):
        raise ValueError("Expected a STIX bundle with up to 50,000 objects")
    return doc


def atomic(value):
    m=PATTERN.fullmatch(value) if isinstance(value,str) else None
    if m is None:
        return None
    key,raw=m.groups()
    if key=="domain-name:value":
        if not raw.isascii():
            raise ValueError("Expected an ASCII or IDNA A-label domain")
        raw=raw.lower().rstrip(".") if not raw.endswith("..") else raw
        if "." not in raw or len(raw)>253 or not all(LABEL.fullmatch(a) for a in raw.split(".")) or raw.split(".")[-1].isdigit():
            raise ValueError("Malformed domain")
        return "domain",raw
    if key in ("ipv4-addr:value","ipv6-addr:value"):
        if "%" in raw:
            raise ValueError("Scoped IP is outside this profile")
        ip=ipaddress.ip_address(raw)
        version=4 if key.startswith("ipv4") else 6
        if ip.version!=version:
            raise ValueError("IP type mismatch")
        return "ipv"+str(version),str(ip)
    if not re.fullmatch("[a-fA-F0-9]{64}",raw):
        raise ValueError("Malformed SHA-256")
    return "sha256",raw.lower()


def build(raw,as_of):
    doc=decode(raw)
    skipped=Counter()
    group=defaultdict(list)
    invalid=set()
    for row in doc["objects"]:
        if not isinstance(row,dict):
            raise ValueError("Bundle contains a non-object row")
        if row.get("type")!="indicator":
            skipped["non_indicator_objects"]+=1;continue
        id_=row.get("id")
        if not stix_id(id_,"indicator"):
            skipped["invalid_indicator_id"]+=1;continue
        try:
            modified=timestamp(row.get("modified"))
            for k in ("revoked",):
                if k in row and type(row[k]) is not bool:
                    raise ValueError("Invalid Boolean")
            group[id_].append((modified,row))
        except ValueError:
            invalid.add(id_)
    result=[]
    source=hashlib.sha256(raw).hexdigest()
    for id_ in sorted(group.keys()|invalid):
        if id_ in invalid:
            skipped["invalid_version_history"]+=1;continue
        versions=[(t,r) for t,r in group[id_] if t<=as_of]
        if not versions:
            skipped["version_not_available_as_of"]+=1;continue
        modified=max(t for t,_ in versions)
        latest=[r for t,r in versions if t==modified]
        if any(r!=latest[0] for r in latest[1:]):
            skipped["conflicting_latest_version"]+=1;continue
        r=latest[0]
        if any(old.get("revoked") for _,old in versions):
            skipped["revoked"]+=1;continue
        if r.get("spec_version")!="2.1" or r.get("pattern_type")!="stix" or r.get("pattern_version","2.1")!="2.1":
            skipped["unsupported_version_or_language"]+=1;continue
        if "object_marking_refs" in r or "granular_markings" in r:
            skipped["marked"]+=1;continue
        try:
            start=timestamp(r.get("valid_from"))
            stop=timestamp(r["valid_until"]) if "valid_until" in r else None
            if stop and stop<=start:
                raise ValueError("Invalid time range")
            if start>as_of:
                skipped["not_yet_active"]+=1;continue
            if stop and stop<=as_of:
                skipped["expired"]+=1;continue
            field=atomic(r.get("pattern"))
            if field is None:
                skipped["outside_atomic_profile"]+=1;continue
        except ValueError:
            skipped["invalid_observable_or_validity"]+=1;continue
        kind,value=field
        result.append(dict(zip(FIELDS,(id_,kind,value,display(start),display(stop) if stop else "",display(modified),source))))
    return {"schema":"nullify.stixbridge.v1","as_of":display(as_of),"bundle_sha256":source,
            "attribution":ATTR,"emitted":len(result),"skip_counts":dict(sorted(skipped.items())),"rows":result}


def main(argv=None):
    print(ATTR,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("--as-of",required=True,help="UTC timestamp e.g. 2026-12-01T00:00:00Z")
    p.add_argument("--format",choices=["json","csv"],default="json")
    a=p.parse_args(argv)
    try:
        with a.bundle.open("rb") as f:
            data=f.read(LIMIT+1)
        result=build(data,timestamp(a.as_of))
        if a.format=="json":
            print(json.dumps(result,sort_keys=True,indent=2))
        else:
            w=csv.DictWriter(sys.stdout,fieldnames=FIELDS,lineterminator="\n")
            w.writeheader();w.writerows(result["rows"])
            print(json.dumps({k:v for k,v in result.items() if k!="rows"},sort_keys=True),file=sys.stderr)
    except (OSError,ValueError,RecursionError) as exc:
        p.exit(2,f"stixbridge: {exc}\n")
    return 0


if __name__=="__main__":
    sys.exit(main())
