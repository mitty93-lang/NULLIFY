# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Produce an offline dependency and approval run sheet for a recovery team."""
import argparse
from collections import defaultdict
import hashlib
import heapq
import json
from pathlib import Path
import re
import sys

CREDIT = ("NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
LIMIT = 2 * 1024 * 1024
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", re.ASCII)


def unique(pairs):
    out = {}
    for k,v in pairs:
        if k in out:
            raise ValueError("duplicate JSON key")
        out[k] = v
    return out


def exact(row, fields):
    if not isinstance(row,dict) or row.keys()!=fields:
        raise ValueError("unexpected or missing fields")


def token(value):
    if not isinstance(value,str) or not TOKEN.fullmatch(value):
        raise ValueError("invalid opaque identifier")
    return value


def parse(data):
    exact(data,{"schema","tasks"})
    if data["schema"]!="nullify.recovery-tasks.v1" or not isinstance(data["tasks"],list) or not 1<=len(data["tasks"])<=5000:
        raise ValueError("expected 1 to 5,000 recovery tasks")
    tasks={}
    for row in data["tasks"]:
        exact(row,{"id","owner","minutes","gate","depends_on"})
        k=token(row["id"]); token(row["owner"])
        if k in tasks:
            raise ValueError("duplicate task")
        if type(row["minutes"]) is not int or not 1<=row["minutes"]<=10080:
            raise ValueError("duration must be 1 to 10,080 minutes")
        if token(row["gate"]) not in {"ready","hold"}:
            raise ValueError("gate must be ready or hold")
        deps=row["depends_on"]
        if not isinstance(deps,list) or len(deps)>64:
            raise ValueError("expected at most 64 prerequisite IDs")
        normalized={token(d) for d in deps}
        if len(normalized)!=len(deps) or k in normalized:
            raise ValueError("repeated or self prerequisite")
        tasks[k]={**row,"depends_on":sorted(normalized)}
    if any(d not in tasks for row in tasks.values() for d in row["depends_on"]):
        raise ValueError("unknown prerequisite")
    return tasks


def plan(data):
    tasks=parse(data)
    children=defaultdict(list)
    pending={k:len(row["depends_on"]) for k,row in tasks.items()}
    for k,row in tasks.items():
        for d in row["depends_on"]:
            children[d].append(k)
    ready=[k for k,p in pending.items() if p==0]
    heapq.heapify(ready)
    calculated={}
    for_order=[]
    for_blocks=[]
    previous={}
    while ready:
        k=heapq.heappop(ready)
        row=tasks[k]; deps=row["depends_on"]
        blockers=[d for d in deps if calculated[d]["finish_minute"] is None]
        hold=row["gate"]=="hold"
        output={"id":k,"owner":row["owner"],"depends_on":deps,"minutes":row["minutes"]}
        if hold or blockers:
            output.update(start_minute=None,finish_minute=None,holding_approval=hold,blocked_by=blockers)
            for_blocks.append(output)
        else:
            # Ties break by prerequisite ID so equivalent input order produces the same path.
            pred=max(deps,key=lambda d:(calculated[d]["finish_minute"],d),default=None)
            start=calculated[pred]["finish_minute"] if pred is not None else 0
            previous[k]=pred
            output.update(start_minute=start,finish_minute=start+row["minutes"],holding_approval=False,blocked_by=[])
            for_order.append(output)
        calculated[k]=output
        for child in children[k]:
            pending[child]-=1
            if pending[child]==0:
                heapq.heappush(ready,child)
    if len(calculated)!=len(tasks):
        raise ValueError("dependency cycle")
    for_order.sort(key=lambda x:(x["start_minute"],x["finish_minute"],x["id"]))
    end=max(for_order,key=lambda x:(x["finish_minute"],x["id"]),default=None)
    path=[]
    at=end["id"] if end else None
    while at is not None:
        path.append(at); at=previous[at]
    return {"schema":"nullify.recovery-sheet.v1","scheduled":for_order,"blocked":for_blocks,
            "scheduled_horizon_minutes":end["finish_minute"] if end else 0,
            "one_longest_scheduled_path":list(reversed(path))}


def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("input",type=Path)
    a=p.parse_args()
    try:
        if not a.input.is_file():
            raise ValueError("input must be a regular file")
        with a.input.open("rb") as f:
            raw=f.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("input exceeds 2 MiB")
        result=plan(json.loads(raw.decode("utf-8"),object_pairs_hook=unique))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (ValueError,OSError,RecursionError) as exc:
        print(f"NULLIFY: {type(exc).__name__}: {exc}",file=sys.stderr)
        return 2
    print(CREDIT,file=sys.stderr)
    print(json.dumps(result,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
