# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Validate declared evidence-register coverage against an offline readiness plan."""
import argparse
import csv
from collections import defaultdict
from datetime import date,timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
IDENT=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}",re.ASCII)
HASH=re.compile(r"[0-9a-f]{64}",re.ASCII)
DATE=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",re.ASCII)
MAX_BYTES=24*1024*1024
MAX_ROWS=40000
DAY=timedelta(days=1)

def need(v,message):
    if not v:
        raise ValueError(message)

def pairs(items):
    out={}
    for k,v in items:
        need(k not in out,"duplicate JSON key")
        out[k]=v
    return out

def read(path):
    p=Path(path)
    need(stat.S_ISREG(p.lstat().st_mode),"expected regular input file")
    fd=os.open(p,os.O_RDONLY | getattr(os,"O_NONBLOCK",0)
               | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_BINARY",0))
    with os.fdopen(fd,"rb") as f:
        need(stat.S_ISREG(os.fstat(f.fileno()).st_mode),"expected regular input file")
        raw=f.read(MAX_BYTES+1)
    need(len(raw)<=MAX_BYTES,"input file exceeds 24 MiB")
    return json.loads(raw,object_pairs_hook=pairs),hashlib.sha256(raw).hexdigest()

def key(v):
    need(type(v) is str and IDENT.fullmatch(v),"invalid identifier")
    return v

def day(v):
    need(type(v) is str and DATE.fullmatch(v),"expected YYYY-MM-DD date")
    d=date.fromisoformat(v)
    need(d<date.max,"maximum representable date unsupported")
    return d

def fields(v,names):
    need(type(v) is dict and set(v)==set(names.split()),"unexpected record fields")

def rows(v):
    need(type(v) is list and len(v)<=MAX_ROWS,"expected array of at most 40,000 records")
    return v

def missing_window(start,end,clips):
    uncovered=[]
    after=end+DAY
    cur=start
    for a,b in sorted(clips):
        if a>cur:
            uncovered.append([cur.isoformat(),(a-DAY).isoformat()])
        cur=max(cur,b+DAY)
    if cur<after:
        uncovered.append([cur.isoformat(),end.isoformat()])
    return uncovered

def run(plan,register,as_of):
    asof=day(as_of)
    fields(plan,"requirements")
    fields(register,"evidence")
    req={}
    for item in rows(plan["requirements"]):
        fields(item,"control kind owner window_start window_end due_on max_review_age_days")
        k=(key(item["control"]),key(item["kind"]))
        start,end,due=[day(item[a]) for a in ("window_start","window_end","due_on")]
        maxage=item["max_review_age_days"]
        need(k not in req,"duplicate control/evidence-kind requirement")
        need(start<=end<=asof,"requirement window must be ordered and end by as-of")
        need(type(maxage) is int and 0<=maxage<=3650,"review age must be an integer from 0 through 3650")
        req[k]=(key(item["owner"]),start,end,due,maxage)
    need(bool(req),"at least one requirement is needed")
    seen=set(); grouped=defaultdict(list); unrelated=0
    for item in rows(register["evidence"]):
        fields(item,"id control kind window_start window_end status reviewed_on sha256")
        k=(key(item["control"]),key(item["kind"])); eid=key(item["id"])
        need(eid not in seen,"duplicate evidence ID")
        seen.add(eid)
        start,end=day(item["window_start"]),day(item["window_end"])
        need(start<=end<=asof,"evidence interval must be ordered and end by as-of")
        status=item["status"]; reviewed=item["reviewed_on"]
        need(status in ("accepted","pending","rejected"),"unrecognized evidence status")
        reviewed=None if reviewed is None else day(reviewed)
        if status=="pending":
            need(reviewed is None,"pending evidence must have null reviewed_on")
        else:
            need(reviewed is not None and end<=reviewed<=asof,"review date must follow the interval and not exceed as-of")
        digest=item["sha256"]
        need(type(digest) is str and HASH.fullmatch(digest),"expected lowercase SHA-256")
        if k in req:
            grouped[k].append((eid,start,end,status,reviewed))
        else:
            unrelated+=1
    output=[]
    count={"requirements":len(req),"covered":0,"evidence_gap":0,"overdue":0,"unmatched_register_rows":unrelated}
    for k,(owner,start,end,due,maxage) in sorted(req.items()):
        source=[];accepted=[]; ignored={"pending":0,"rejected":0,"stale_review":0,"outside_required_window":0}
        for eid,a,b,status,reviewed in grouped[k]:
            left,right=max(a,start),min(b,end)
            if left>right:
                ignored["outside_required_window"]+=1
            elif status!="accepted":
                ignored[status]+=1
            elif (asof-reviewed).days>maxage:
                ignored["stale_review"]+=1
            else:
                source.append(eid); accepted.append((left,right))
        gaps=missing_window(start,end,accepted)
        st="evidence_gap" if gaps else "covered"
        overdue=bool(gaps and asof>due)
        count[st]+=1;count["overdue"]+=overdue
        output.append({"control":k[0],"kind":k[1],"owner":owner,"status":st,
                       "due_on":due.isoformat(),"overdue":overdue,"uncovered_date_intervals":gaps,
                       "accepted_register_ids":sorted(source),"excluded_rows":ignored,
                       "action":"collect_or_review_evidence" if gaps else None})
    return {"schema":"attestprep.register.v1","as_of":as_of,"summary":count,"requirements":output}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of",required=True)
    p.add_argument("--format",choices=("json","csv"),default="json")
    p.add_argument("--require-complete",action="store_true")
    p.add_argument("--stdin",action="store_true",help="read a single JSON object containing plan and evidence_register")
    p.add_argument("plan",nargs="?")
    p.add_argument("register",nargs="?")
    a=p.parse_args(argv)
    try:
        if a.stdin:
            need(a.plan is None and a.register is None,"stdin mode takes no positional files")
            raw=sys.stdin.buffer.read(MAX_BYTES+1)
            need(len(raw)<=MAX_BYTES,"stdin exceeds 24 MiB")
            payload=json.loads(raw,object_pairs_hook=pairs)
            fields(payload,"plan evidence_register")
            report=run(payload["plan"],payload["evidence_register"],a.as_of)
            report["input_sha256"]={"stdin":hashlib.sha256(raw).hexdigest()}
        else:
            need(a.plan is not None and a.register is not None,"supply plan and register JSON files or use --stdin")
            pl,ph=read(a.plan);reg,rh=read(a.register)
            report=run(pl,reg,a.as_of)
            report["input_sha256"]={"plan":ph,"register":rh}
        if a.format=="json":
            print(json.dumps(report,sort_keys=True,indent=2))
        else:
            w=csv.writer(sys.stdout,lineterminator="\n")
            w.writerow(("owner","control","kind","due_on","overdue","uncovered_date_intervals"))
            for r in sorted(report["requirements"],key=lambda j:(j["due_on"],j["owner"],j["control"],j["kind"])):
                if r["status"]=="evidence_gap":
                    w.writerow((r["owner"],r["control"],r["kind"],r["due_on"],str(r["overdue"]).lower(),
                                ";".join(f"{left}/{right}" for left,right in r["uncovered_date_intervals"])))
    except (OSError,ValueError,TypeError,OverflowError,RecursionError) as e:
        p.exit(2,f"{e}\n")
    return 3 if a.require_complete and report["summary"]["evidence_gap"] else 0

if __name__=="__main__":
    raise SystemExit(main())
