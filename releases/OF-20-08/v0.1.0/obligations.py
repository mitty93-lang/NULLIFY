# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Turn a local obligations ledger into an escalation report or iCalendar file."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

CREDIT="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}")
DAY=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
FIELDS={"id","label","owner","due","status","receipt"}


def identifier(s):
    return isinstance(s,str) and ID.fullmatch(s) is not None


def day(s):
    if not isinstance(s,str) or not DAY.fullmatch(s):
        raise ValueError("expected a YYYY-MM-DD date")
    return date.fromisoformat(s)


def unique(fields):
    result={}
    for key,v in fields:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key]=v
    return result


def load(path):
    limit=8*1024*1024
    if not path.is_file():
        raise ValueError("ledger must be a regular file")
    with path.open("rb") as f:
        data=f.read(limit+1)
    if len(data)>limit:
        raise ValueError("ledger exceeds 8 MiB")
    return json.loads(data.decode("utf-8-sig"),object_pairs_hook=unique)


def review(ledger,as_of,window):
    if not isinstance(ledger,list) or not 0<=len(ledger)<=20000 or not 0<=window<=366:
        raise ValueError("expected up to 20,000 records and an escalation window of 0–366 days")
    seen=set()
    entries=[]
    for i,row in enumerate(ledger,1):
        if not isinstance(row,dict) or set(row)!=FIELDS:
            raise ValueError(f"invalid ledger fields at row {i}")
        key,label,owner,due,status,receipt=(row[k] for k in ("id","label","owner","due","status","receipt"))
        if not identifier(key) or key in seen or not identifier(owner):
            raise ValueError(f"duplicate or invalid obligation/owner ID at row {i}")
        seen.add(key)
        if not isinstance(label,str) or not label.strip() or len(label)>200 or not all(c.isprintable() or c=="\n" for c in label):
            raise ValueError(f"invalid label at row {i}")
        if status not in ("open","blocked","closed") or (receipt is not None and not identifier(receipt)):
            raise ValueError(f"invalid status or receipt at row {i}")
        if status=="closed" and not receipt:
            raise ValueError(f"closed obligation requires a receipt at row {i}")
        delta=(day(due)-as_of).days
        bucket="closed" if status=="closed" else "overdue" if delta<0 else "due_today" if delta==0 else "upcoming" if delta<=window else "later"
        escalate=status!="closed" and (status=="blocked" or bucket in ("overdue","due_today","upcoming"))
        entries.append(dict(id=key,label=label,owner=owner,due=due,status=status,days_to_due=delta,
                            bucket=bucket,escalate=escalate))
    entries.sort(key=lambda e:(e["due"],e["id"]))
    return {"schema":"nullify.compliance-calendar.v1","as_of":as_of.isoformat(),"escalation_window_days":window,
            "counts":dict(Counter(e["bucket"] for e in entries)),
            "escalation_ids":[e["id"] for e in entries if e["escalate"]],"entries":entries}


def escape(text):
    return text.replace("\\","\\\\").replace("\n","\\n").replace(",","\\,").replace(";","\\;")


def fold(line):
    parts=[]
    chunk=bytearray()
    for ch in line:
        value=ch.encode("utf-8")
        if len(chunk)+len(value)>75:
            parts.append(bytes(chunk))
            chunk=bytearray(b" ")
        chunk.extend(value)
    parts.append(bytes(chunk))
    return b"\r\n".join(parts)


def calendar(report,calendar_id):
    if not identifier(calendar_id):
        raise ValueError("invalid calendar ID")
    stamp=report["as_of"].replace("-","")+"T000000Z"
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Synthicsoft Labs LLC//NULLIFY Obligations//EN","CALSCALE:GREGORIAN"]
    for e in report["entries"]:
        if e["status"]=="closed":
            continue
        handle=hashlib.sha256((calendar_id+"\x00"+e["id"]).encode()).hexdigest()+"@nullify.local"
        lines+=["BEGIN:VEVENT","UID:"+handle,"DTSTAMP:"+stamp,
                "DTSTART;VALUE=DATE:"+e["due"].replace("-",""),
                "SUMMARY:"+escape(e["label"]),"TRANSP:TRANSPARENT","END:VEVENT"]
    lines.append("END:VCALENDAR")
    return b"\r\n".join(map(fold,lines))+b"\r\n"


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger",type=Path)
    p.add_argument("--as-of",required=True);p.add_argument("--window",type=int,default=30)
    p.add_argument("--format",choices=("json","ics"),default="json")
    p.add_argument("--calendar-id",default="local")
    a=p.parse_args()
    try:
        report=review(load(a.ledger),day(a.as_of),a.window)
        if a.format=="ics":
            sys.stdout.buffer.write(calendar(report,a.calendar_id))
        else:
            print(json.dumps(report,sort_keys=True,indent=2))
    except (ValueError,OSError,RecursionError) as exc:
        print(f"ledger rejected: {exc}",file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    sys.exit(main())
