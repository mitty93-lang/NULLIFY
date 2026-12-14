"""Schedule approved integration milestones without applying changes."""
import argparse, hashlib, json, re, sys
from collections import Counter, defaultdict
from heapq import heapify, heappop, heappush
from pathlib import Path

AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
LIMIT=8*1024*1024
IDENT=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}")

def fields(row, expected):
    if not isinstance(row,dict) or set(row)!=set(expected.split()):
        raise ValueError("expected fields: "+expected)
    return row

def ident(value):
    if not isinstance(value,str) or not IDENT.fullmatch(value):
        raise ValueError("invalid identifier")
    return value

def integer(value, lower, upper):
    if type(value) is not int or not lower<=value<=upper:
        raise ValueError("integer outside supported range")
    return value

def pairs(items):
    d={}
    for k,v in items:
        if k in d:
            raise ValueError("duplicate field")
        d[k]=v
    return d

def plan(doc):
    fields(doc,"owners milestones")
    if not isinstance(doc["owners"],dict) or not doc["owners"]:
        raise ValueError("no owners")
    capacity={ident(k):integer(v,1,64) for k,v in doc["owners"].items()}
    rows=doc["milestones"]
    if not isinstance(rows,list) or not 1<=len(rows)<=20000:
        raise ValueError("expected 1–20,000 milestones")
    jobs={}
    for m in rows:
        fields(m,"id owner days deadline predecessors")
        key,owner=ident(m["id"]),ident(m["owner"])
        if key in jobs or owner not in capacity:
            raise ValueError("duplicate milestone or unknown owner")
        duration=integer(m["days"],1,366)
        due=integer(m["deadline"],1,10000000)
        if not isinstance(m["predecessors"],list) or len(m["predecessors"])>500:
            raise ValueError("invalid predecessors")
        before=[ident(x) for x in m["predecessors"]]
        if len(set(before))!=len(before):
            raise ValueError("duplicate predecessor")
        jobs[key]=(owner,duration,due,before)
    outgoing=defaultdict(list)
    indegree={}
    for key,(_,_,_,before) in jobs.items():
        if set(before)-jobs.keys():
            raise ValueError("unknown predecessor on "+key)
        indegree[key]=len(before)
        for p in before:
            outgoing[p].append(key)
    ready=[(jobs[k][2], k) for k,n in indegree.items() if not n]
    heapify(ready)
    lanes={k:[(0,i) for i in range(v)] for k,v in capacity.items()}
    finish={}
    schedule=[]
    while ready:
        _,key=heappop(ready)
        owner,duration,due,before=jobs[key]
        available,lane=heappop(lanes[owner])
        earliest=max((finish[x] for x in before),default=0)
        start=max(available,earliest)
        end=start+duration
        finish[key]=end
        heappush(lanes[owner],(end,lane))
        schedule.append({"id":key,"owner":owner,"lane":lane+1,
                         "start_day":start,"finish_day_exclusive":end,"due_boundary":due,
                         "late_by_days":max(0,end-due),"capacity_wait_days":start-earliest,
                         "predecessors":sorted(before)})
        for successor in outgoing[key]:
            indegree[successor]-=1
            if not indegree[successor]:
                heappush(ready,(jobs[successor][2],successor))
    if len(finish)!=len(jobs):
        raise ValueError("dependency cycle; no roadmap generated")
    late=Counter(x["owner"] for x in schedule if x["late_by_days"])
    return {"schema":"merge-road/v1","milestone_count":len(jobs),"finish_boundary":max(finish.values()),
            "late_count":sum(late.values()),"late_by_owner":dict(late),
            "roadmap":sorted(schedule,key=lambda x:(x["start_day"],x["id"]))}

def main():
    ap=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    ap.add_argument("plan",type=Path)
    a=ap.parse_args()
    try:
        with a.plan.open("rb") as stream:
            raw=stream.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("input exceeds 8 MiB")
        report=plan(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
        report["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,RecursionError) as exc:
        print("MergeRoad: "+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2,sort_keys=True))
    return int(report["late_count"]>0)

if __name__=="__main__":
    sys.exit(main())
