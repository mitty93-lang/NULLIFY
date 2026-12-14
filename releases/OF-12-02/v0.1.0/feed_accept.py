# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Verify complete-bucket coverage before accepting a telemetry feed."""
import argparse,collections,datetime,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
EPOCH=datetime.datetime(1970,1,1,tzinfo=datetime.timezone.utc)
def stamp(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ",x):raise ValueError("UTC timestamp required")
    return (datetime.datetime.fromisoformat(x[:-1]+"+00:00")-EPOCH)//datetime.timedelta(seconds=1)
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque ID")
    return x
def integer(x,a,b):
    if type(x) is not int or not a<=x<=b:raise ValueError("invalid integer")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def verify(x):
    fields(x,"start end bucket_seconds required events")
    a,b=map(stamp,(x["start"],x["end"]))
    step=integer(x["bucket_seconds"],1,86400)
    n=(b-a)//step
    if not 1<=n<=10000 or (b-a)%step:raise ValueError("window must contain 1 to 10000 complete buckets")
    if not isinstance(x["required"],dict) or not 1<=len(x["required"])<=500 or n*len(x["required"])>100000:
        raise ValueError("invalid source count or source/bucket size")
    required={ident(k):integer(v,1,100000) for k,v in x["required"].items()}
    e=x["events"]
    if not isinstance(e,list) or len(e)>100000:raise ValueError("invalid event list")
    seen=set(); counts=collections.Counter(); duplicate=outside=0
    for r in e:
        fields(r,"source id time")
        src,k,t=ident(r["source"]),ident(r["id"]),stamp(r["time"])
        if src not in required:raise ValueError("untracked source")
        if (src,k) in seen:
            duplicate+=1
            continue
        seen.add((src,k))
        if not a<=t<b:outside+=1
        else:counts[src,(t-a)//step]+=1
    reports=[]
    for src,threshold in sorted(required.items()):
        deficits=[{"start_offset_seconds":j*step,"observed":counts[src,j]} for j in range(n) if counts[src,j]<threshold]
        reports.append({"source":src,"required_per_bucket":threshold,"deficits":deficits})
    return {"schema":"feed-accept/v1","window_start":x["start"],"bucket_seconds":step,"buckets":n,
            "duplicate_records":duplicate,"out_of_range_records":outside,"sources":reports,
            "accepted":not(duplicate or outside or any(r["deficits"] for r in reports))}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("register",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().register.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=verify(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True));return int(not o["accepted"])
    except (OSError,ValueError,RecursionError) as e:print("FeedAccept: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
