# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Reconcile local indicator exports with source provenance and time windows."""
import argparse
from collections import defaultdict
from datetime import datetime
import ipaddress
import json
from pathlib import Path
import re
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT=4*1024*1024
SOURCE=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
LABEL=re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")
TIME=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
SHA=re.compile(r"[A-Fa-f0-9]{64}")


def unique(pairs):
    out={}
    for key,val in pairs:
        if key in out:
            raise ValueError("duplicate JSON property")
        out[key]=val
    return out


def load(path):
    if not path.is_file():
        raise ValueError("feed must be a regular file")
    with path.open("rb") as f:
        raw=f.read(LIMIT+1)
    if len(raw)>LIMIT:
        raise ValueError("feed exceeds 4 MiB")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique)


def timestamp(s):
    if not isinstance(s,str) or not TIME.fullmatch(s):
        raise ValueError("timestamp must be UTC YYYY-MM-DDTHH:MM:SSZ")
    datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
    return s


def normalized(kind,val):
    if not isinstance(val,str):
        raise ValueError("indicator value must be text")
    if kind=="ip":
        if "%" in val:
            raise ValueError("IPv6 zone identifiers are not supported")
        return str(ipaddress.ip_address(val))
    if kind=="domain":
        name=val.removesuffix(".")
        if len(name)>253 or "." not in name or not all(LABEL.fullmatch(q) for q in name.split(".")):
            raise ValueError("domain must be a literal ASCII DNS name")
        if name.rsplit(".",1)[1].isdigit():
            raise ValueError("domain final label cannot be all numeric")
        return name.lower()
    if kind=="sha256" and SHA.fullmatch(val):
        return val.lower()
    raise ValueError("unsupported indicator kind or malformed value")


def reconcile(feeds,as_of):
    now=timestamp(as_of)
    if not 1<=len(feeds)<=16:
        raise ValueError("provide 1 through 16 feeds")
    aggregate=defaultdict(set)
    sources=set()
    total=0
    for feed in feeds:
        if not isinstance(feed,dict) or feed.keys()!={"schema","source","indicators"} or feed["schema"]!="nullify.indicator-feed.v1":
            raise ValueError("unsupported feed schema")
        source=feed["source"]
        if not isinstance(source,str) or not SOURCE.fullmatch(source) or source in sources:
            raise ValueError("invalid or duplicate feed source")
        sources.add(source)
        rows=feed["indicators"]
        if not isinstance(rows,list):
            raise ValueError("indicators must be an array")
        total+=len(rows)
        if total>20000:
            raise ValueError("combined feeds exceed 20000 input records")
        for row in rows:
            if not isinstance(row,dict) or row.keys()!={"kind","value","observed_at","expires_at"}:
                raise ValueError("invalid indicator record")
            kind=row["kind"]
            value=normalized(kind,row["value"])
            observed=timestamp(row["observed_at"])
            until=timestamp(row["expires_at"])
            if until<=observed:
                raise ValueError("expires_at must be after observed_at")
            aggregate[kind,value].add((source,observed,until))
    out=[]
    for (kind,value),evidence in sorted(aggregate.items()):
        items=[]
        for source,observed,until in sorted(evidence):
            status="future" if observed>now else "expired" if now>=until else "active"
            items.append({"source":source,"observed_at":observed,"expires_at":until,"status":status})
        out.append({"kind":kind,"value":value,
                    "active":any(item["status"]=="active" for item in items),"evidence":items})
    active=sum(row["active"] for row in out)
    return {"schema":"nullify.indicator-reconciliation.v1","as_of":now,"totals":{"input_records":total,
            "unique_indicators":len(out),"active_indicators":active,"inactive_indicators":len(out)-active},
            "indicators":out}


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of",required=True)
    p.add_argument("feeds",type=Path,nargs="+")
    a=p.parse_args(argv)
    try:
        if len(a.feeds)>16:
            raise ValueError("provide at most 16 feeds")
        report=reconcile([load(path) for path in a.feeds],a.as_of)
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print(f"feed error: {e}",file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2))
    return 0


if __name__=="__main__":
    sys.exit(main())
