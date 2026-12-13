# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Normalize local CloudEvents JSON exports into a metadata-only UTC timeline."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

CREDIT = ("NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
LIMIT=4*1024*1024
TIME=re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.([0-9]{1,9}))?(Z|[+-][0-9]{2}:[0-9]{2})")


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON object key")
        out[k]=v
    return out


def reject_constant(_):
    raise ValueError("JSON non-finite constants are not accepted")


class DecimalToken(str):
    """Retain a JSON number's exact text without binary64 collapse."""


def parse(s):
    return json.loads(s,object_pairs_hook=unique,parse_constant=reject_constant,parse_float=DecimalToken)


def typed(value):
    if isinstance(value,dict):
        return ["object",[[k,typed(v)] for k,v in sorted(value.items())]]
    if isinstance(value,list):
        return ["list",[typed(x) for x in value]]
    if isinstance(value,DecimalToken):
        return ["decimal",str(value)]
    return ["value",value]


def event_time(v):
    if v is None:return None
    m=TIME.fullmatch(v) if type(v) is str else None
    if m is None:raise ValueError("time must be RFC 3339 with an explicit offset and up to nine fractional digits")
    core, fractional, zone=m.groups()
    if zone=="-00:00" or (zone!="Z" and (int(zone[1:3])>23 or int(zone[4:])>59)):
        raise ValueError("time offset is unknown or invalid")
    try:base=datetime.fromisoformat(core+("+00:00" if zone=="Z" else zone)).astimezone(timezone.utc)
    except (ValueError,OverflowError):raise ValueError("invalid or unsupported UTC time") from None
    return base.isoformat(timespec="seconds")[:-6]+"."+(fractional or "").ljust(9,"0")+"Z"


def label(v,maxlen):
    if type(v) is not str or not v.strip() or len(v)>maxlen or any(ord(ch)<32 or ord(ch)==127 or 0xD800<=ord(ch)<=0xDFFF for ch in v):
        raise ValueError("invalid bounded CloudEvents identity or type")
    return v


def convert(inputs,mode):
    located={}
    digests=set()
    count=0
    for raw in inputs:
        if len(raw)>LIMIT:raise ValueError("input exceeds 4 MiB")
        digest=hashlib.sha256(raw).hexdigest()
        digests.add(digest)
        content=raw.decode("utf-8")
        if mode=="json":
            d=parse(content)
            rows=enumerate(d if isinstance(d,list) else [d],1)
        elif mode=="jsonl":
            rows=((n,parse(x)) for n,x in enumerate(content.split("\n"),1) if x.strip())
        else:raise ValueError("unknown input format")
        for n,event in rows:
            count+=1
            if count>50000:raise ValueError("input exceeds 50,000 event occurrences")
            if not isinstance(event,dict) or event.get("specversion")!="1.0":
                raise ValueError("expected structured CloudEvents 1.0 event")
            source=label(event.get("source"),512)
            identity=label(event.get("id"),256)
            event_type=label(event.get("type"),256)
            stamp=event_time(event.get("time"))
            # A repeated identity must describe the same structured event; do not expose its data.
            canonical=hashlib.sha256(json.dumps(typed(event),separators=(",",":"),allow_nan=False).encode("ascii")).hexdigest()
            key=source,identity
            if key in located and located[key][1]!=canonical:
                raise ValueError("conflicting event for the same source and ID")
            record,_,locations=located.setdefault(key,({"source":source,"id":identity,"type":event_type,
                                                       "time_utc":stamp},canonical,set()))
            locations.add((digest,n))
    timed=[];untimed=[]
    for row,_,locations in located.values():
        row["source_records"]=[{"input_sha256":h,"record":n} for h,n in sorted(locations)]
        (untimed if row["time_utc"] is None else timed).append(row)
    return {"schema":"nullify.cloud-timeline.v1","inputs_sha256":sorted(digests),"input_occurrences":count,
            "timed":sorted(timed,key=lambda r:(r["time_utc"],r["source"],r["id"])),
            "untimed":sorted(untimed,key=lambda r:(r["source"],r["id"]))}


def read(path):
    if not path.is_file():raise ValueError("each input must be a regular file")
    with path.open("rb") as f:return f.read(LIMIT+1)


def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("input",type=Path,nargs="+")
    p.add_argument("--format",choices=("json","jsonl"),default="json")
    a=p.parse_args()
    try:
        if len(a.input)>16:raise ValueError("accepts at most 16 inputs")
        result=convert((read(f) for f in a.input),a.format)
    except (OSError,ValueError,RecursionError) as exc:
        print(f"NULLIFY: {type(exc).__name__}: {exc}",file=sys.stderr);return 2
    print(CREDIT,file=sys.stderr)
    print(json.dumps(result,indent=2));return 0


if __name__=="__main__":raise SystemExit(main())
