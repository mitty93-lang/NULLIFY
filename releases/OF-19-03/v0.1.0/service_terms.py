# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile exported managed-service coverage and outage records."""
import argparse,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path

def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,80}",x):raise ValueError("invalid identifier")
    return x

def time(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",x):raise ValueError("invalid UTC minute")
    return datetime.fromisoformat(x[:-1]+"+00:00")

def shape(obj,names):
    if not isinstance(obj,dict) or set(obj)!=set(names.split()):raise ValueError("invalid record fields")

def rows(x):
    if not isinstance(x,list) or len(x)>25000:raise ValueError("expected bounded row array")
    return x

def merged_minutes(intervals):
    acc=[]
    for a,b in sorted(intervals):
        if not acc or a>acc[-1][1]:acc.append((a,b))
        else:acc[-1]=(acc[-1][0],max(acc[-1][1],b))
    return sum(int((b-a)//timedelta(minutes=1)) for a,b in acc)

def run(d):
    shape(d,"start end plans coverage outages")
    start,end=time(d["start"]),time(d["end"])
    if start.year>9998 or start.day!=1 or start.hour or start.minute or end!=start.replace(year=start.year+(start.month==12),month=start.month%12+1):
        raise ValueError("reporting interval must be one UTC calendar month")
    total=int((end-start)//timedelta(minutes=1))
    plans={}
    for row in rows(d["plans"]):
        shape(row,"service monthly_budget_minutes owner")
        sid=word(row["service"]); word(row["owner"])
        n=row["monthly_budget_minutes"]
        if sid in plans or type(n) is not int or not 0<=n<=total:raise ValueError("invalid or duplicate service plan")
        plans[sid]=row
    if not plans:raise ValueError("missing service plan")
    def times(kind):
        result={sid:[] for sid in plans}
        for row in rows(d[kind]):
            shape(row,"service start end")
            sid=word(row["service"]); a,b=time(row["start"]),time(row["end"])
            if sid not in plans or a>=b:raise ValueError("unknown service or inverted interval")
            a=max(a,start); b=min(b,end)
            if a<b:result[sid].append((a,b))
        return result
    coverage,outages=times("coverage"),times("outages")
    output=[]
    for sid,plan in sorted(plans.items()):
        seen,down=merged_minutes(coverage[sid]),merged_minutes(outages[sid])
        bounds=plan["monthly_budget_minutes"]
        issues=[]
        if seen<total:issues.append("incomplete_observation")
        if down>bounds:issues.append("allowance_exceeded")
        output.append(dict(service=sid,owner=plan["owner"],observed_minutes=seen,missing_observation_minutes=total-seen,recorded_outage_minutes=down,budget_minutes=bounds,remaining_minutes=bounds-down,findings=issues))
    return dict(start=d["start"],end=d["end"],period_minutes=total,services=output)

def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d

def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("snapshot",type=Path);path=cli.parse_args().snapshot
    try:
        with path.open("rb") as stream:raw=stream.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=run(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (OSError,ValueError,RecursionError) as error:
        print("Input rejected: "+str(error),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True))
    return int(any(x["findings"] for x in r["services"]))

if __name__=="__main__":sys.exit(main())
