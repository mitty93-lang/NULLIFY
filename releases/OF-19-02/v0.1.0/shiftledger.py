# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""ShiftLedger: audit a shared security operations handoff offline."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}",re.ASCII)
UTC=timezone.utc
TIME=re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)")
CAP=4*1024*1024
MAX_GAPS=25000


def obj(x, fields):
    if not isinstance(x,dict) or set(x)!=set(fields.split()):
        raise ValueError("Expected exactly these fields: "+fields)
    return x


def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("Identifiers must use letters, digits, dot, underscore or hyphen.")
    return x


def stamp(s):
    if not isinstance(s,str) or not TIME.fullmatch(s):
        raise ValueError("Use timestamp with seconds and explicit offset.")
    try:
        return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(UTC)
    except (OverflowError,ValueError):
        raise ValueError("Invalid timestamp.") from None


def fmt(x):
    return x.isoformat(timespec="seconds").replace("+00:00","Z")


def array(x,cap,needed=False):
    if not isinstance(x,list) or len(x)>cap or (needed and not x):
        raise ValueError("Unexpected list length.")
    return x


def unique(pairs):
    output={}
    for k,v in pairs:
        if k in output:
            raise ValueError("Duplicate JSON key.")
        output[k]=v
    return output


def merge(intervals):
    result=[]
    for a,b in sorted(intervals):
        if result and a<=result[-1][1]:
            result[-1]=(result[-1][0],max(b,result[-1][1]))
        else:
            result.append((a,b))
    return result


def gaps(intervals,start,end,required):
    # Sweep intervals by instant, reference-counting people who have overlapping shifts.
    events=defaultdict(Counter)
    events[start].clear()
    events[end].clear()
    for a,b,person in intervals:
        a,b=max(a,start),min(b,end)
        if a<b:
            events[a][person]+=1
            events[b][person]-=1
    people={}
    times=sorted(events)
    result=[]
    for a,b in zip(times,times[1:]):
        for person,n in events[a].items():
            count=people.get(person,0)+n
            if count:
                people[person]=count
            elif person in people:
                del people[person]
        seen=len(people)
        if seen<required:
            if result and result[-1][1]==a and result[-1][2]==seen:
                result[-1]=(result[-1][0],b,seen)
            else:
                result.append((a,b,seen))
    return result


def audit(blob):
    if len(blob)>CAP:
        raise ValueError("Plan exceeds 4 MiB.")
    data=obj(json.loads(blob.decode("utf-8"),object_pairs_hook=unique),
             "start end check_at coverage shifts routes tickets")
    start,end,at=(stamp(data[k]) for k in ("start","end","check_at"))
    if not start<=at<end or end-start>timedelta(days=366):
        raise ValueError("The check instant must be in a nonempty window of at most 366 days.")
    roles=defaultdict(list)
    owners=defaultdict(list)
    for x in array(data["shifts"],20000):
        r=obj(x,"team role person start end")
        team,role,person=(ident(r[k]) for k in ("team","role","person"))
        a,b=(stamp(r[k]) for k in ("start","end"))
        if b<=a:
            raise ValueError("Shift end must follow its start.")
        roles[team,role].append((a,b,person))
        owners[team,person].append((a,b))
    coverage={}
    for r in array(data["coverage"],100,True):
        obj(r,"team role min_on_duty")
        key=(ident(r["team"]),ident(r["role"])); n=r["min_on_duty"]
        if key in coverage or type(n) is not int or not 1<=n<=100:
            raise ValueError("Duplicate coverage rule or invalid min_on_duty.")
        coverage[key]=n
    routes={}
    for r in array(data["routes"],50,True):
        obj(r,"priority targets")
        p=ident(r["priority"])
        items=[]
        for target in array(r["targets"],20,True):
            obj(target,"team role")
            items.append((ident(target["team"]),ident(target["role"])))
        if p in routes or len(items)!=len(set(items)):
            raise ValueError("Duplicate priority route or target.")
        routes[p]=items

    coverage_gaps=[]
    for (team,role),n in sorted(coverage.items()):
        for a,b,available in gaps(roles[team,role],start,end,n):
            if len(coverage_gaps)>=MAX_GAPS:
                raise ValueError("Report exceeds the gap limit; split the plan into shorter windows.")
            coverage_gaps.append({"team":team,"role":role,"start":fmt(a),"end":fmt(b),
                                  "required":n,"on_duty":available})
    route_gaps=[]
    eligible={}
    for p,targets in sorted(routes.items()):
        pool=[i for t in targets for i in roles[t]]
        eligible[p]=[]
        for team,role in targets:
            who=min((person for a,b,person in roles[team,role] if a<=at<b),default=None)
            if who is not None:
                eligible[p]=[{"team":team,"role":role,"person":who}]
                break
        for a,b,_ in gaps(pool,start,end,1):
            if len(coverage_gaps)+len(route_gaps)>=MAX_GAPS:
                raise ValueError("Report exceeds the gap limit; split the plan into shorter windows.")
            route_gaps.append({"priority":p,"start":fmt(a),"end":fmt(b)})
    periods={}
    for k,values in owners.items():
        blocks=merge(values)
        periods[k]=([a for a,b in blocks],[b for a,b in blocks])

    issue=[]
    seen=set()
    for ticket in array(data["tickets"],20000):
        obj(ticket,"id priority team owner state due")
        key,p,team=(ident(ticket[k]) for k in ("id","priority","team"))
        if key in seen or p not in routes:
            raise ValueError("Duplicate ticket or unknown ticket priority.")
        seen.add(key)
        person=ident(ticket["owner"]) if ticket["owner"] is not None else None
        due=stamp(ticket["due"]) if ticket["due"] is not None else None
        status=ticket["state"]
        if status not in ("open","resolved"):
            raise ValueError("Ticket state must be open or resolved.")
        if status=="resolved":
            continue
        codes=[]
        if person is None:
            codes.append("unassigned")
        else:
            starts,ends=periods.get((team,person),([],[]))
            idx=bisect_right(starts,at)-1
            if idx<0 or at>=ends[idx]:
                codes.append("owner_off_duty")
        if due is not None and due<=at:
            codes.append("due_or_overdue")
        if not eligible[p]:
            codes.append("no_escalation_contact")
        if codes:
            issue.append({"id":key,"priority":p,"team":team,"owner":person,"issues":codes,
                          "due":fmt(due) if due is not None else None,"escalation":eligible[p][:1]})
    return {"credit":CREDIT,"plan_sha256":hashlib.sha256(blob).hexdigest(),
            "window":{"start":fmt(start),"end":fmt(end),"checked_at":fmt(at)},
            "coverage_gaps":coverage_gaps,"escalation_gaps":route_gaps,
            "ticket_issues":sorted(issue,key=lambda x:x["id"]),"pass":not (coverage_gaps or route_gaps or issue)}


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("--format",choices=["json","csv"],default="json")
    a=p.parse_args()
    try:
        with a.plan.open("rb") as f:
            data=audit(f.read(CAP+1))
    except (OSError,ValueError,RecursionError) as e:
        p.exit(2,"shiftledger: "+str(e)+"\n")
    if a.format=="json":
        print(json.dumps(data,sort_keys=True,indent=2))
    else:
        w=csv.writer(sys.stdout,lineterminator="\n")
        w.writerow(["kind","identifier","start","end","details","plan_sha256"])
        h=data["plan_sha256"]
        for row in data["coverage_gaps"]:
            w.writerow(["coverage",row["team"]+"/"+row["role"],row["start"],row["end"],f'{row["on_duty"]}/{row["required"]}',h])
        for row in data["escalation_gaps"]:
            w.writerow(["escalation",row["priority"],row["start"],row["end"],"no_contact",h])
        for row in data["ticket_issues"]:
            w.writerow(["ticket",row["id"],data["window"]["checked_at"],row["due"],";".join(row["issues"]),h])
    return int(not data["pass"])


if __name__=="__main__":
    sys.exit(main())
