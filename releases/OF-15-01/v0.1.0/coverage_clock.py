# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Audit weekly retainer activation coverage from saved records."""
import argparse,json,re,sys
from collections import defaultdict
from datetime import date
from pathlib import Path

def form(value,pattern,problem):
    if not isinstance(value,str) or not re.fullmatch(pattern,value):raise ValueError(problem)
    return value
def token(s):return form(s,r"[A-Za-z0-9_.:-]{1,80}","invalid identifier")
def day(s):return date.fromisoformat(form(s,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def shape(row,fields):
    if not isinstance(row,dict) or set(row)!=set(fields.split()):raise ValueError("unexpected fields")
def rows(value):
    if not isinstance(value,list) or len(value)>10000:raise ValueError("expected bounded array")
    return value

def intervals(items,staff):
    groups=defaultdict(list)
    for x in rows(items):
        shape(x,"lane weekday start end"+(" team" if staff else ""))
        lane=token(x["lane"]); wd,a,b=x["weekday"],x["start"],x["end"]
        if any(type(t) is not int for t in (wd,a,b)) or not (0<=wd<=6 and 0<=a<b<=1440):
            raise ValueError("invalid weekly interval")
        groups[(lane,wd)].append((a,b,token(x["team"]) if staff else None))
    return groups

def audit(x):
    shape(x,"as_of max_age_days promises staffing drills")
    dt=day(x["as_of"]);age=x["max_age_days"]
    if type(age) is not int or not 0<=age<=365:raise ValueError("invalid drill lookback")
    promises=intervals(x["promises"],False);staff=intervals(x["staffing"],True)
    if not promises:raise ValueError("no promised coverage")
    drill={}
    teams={team for rows_ in staff.values() for _,_,team in rows_}
    for x in rows(x["drills"]):
        shape(x,"team date result receipt")
        t=token(x["team"]); observed=day(x["date"]);token(x["receipt"])
        if t in drill or t not in teams or observed>dt or x["result"] not in ("pass","fail"):
            raise ValueError("invalid, duplicate, unknown or future drill")
        drill[t]=x["result"]=="pass" and (dt-observed).days<=age
    guests=sorted(teams-{t for t,valid in drill.items() if valid})
    total=0;missing=0;gaps=[]
    for (lane,wd),windows in sorted(promises.items()):
        diff_a=[0]*1441;diff_b=[0]*1441
        for a,b,_ in windows:diff_a[a]+=1;diff_a[b]-=1
        for a,b,t in staff.get((lane,wd),()):
            if drill.get(t,False):diff_b[a]+=1;diff_b[b]-=1
        p=s=0; since=None
        for i in range(1441):
            p+=diff_a[i];s+=diff_b[i]
            total+=int(p>0)
            if p and not s:
                missing+=1
                if since is None:since=i
            elif since is not None:
                gaps.append(dict(lane=lane,weekday=wd,start=since,end=i));since=None
    return dict(promised_minutes=total,unverified_minutes=missing,gaps=gaps,teams_without_current_pass=guests)

def pairs(value):
    d=dict(value)
    if len(d)!=len(value):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        out=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(bool(out["gaps"]))
if __name__=="__main__":sys.exit(main())
