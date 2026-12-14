"""Find retained staffing gaps from approved availability and activation commitments."""
import argparse
from collections import Counter,defaultdict
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys

AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,64}")
DATE=re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ")
LIMIT=8*1024*1024
EPOCH=dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)

def obj(x, keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):
        raise ValueError("expected fields "+keys)
    return x

def unique(pairs):
    d={}
    for key,val in pairs:
        if key in d:
            raise ValueError("duplicate JSON field")
        d[key]=val
    return d

def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid identifier")
    return x

def whole(x,lo,hi):
    if type(x) is not int or not lo<=x<=hi:
        raise ValueError("integer outside permitted range")
    return x

def minute(x):
    if not isinstance(x,str) or not DATE.fullmatch(x):
        raise ValueError("use UTC YYYY-MM-DDTHH:MMZ")
    return (dt.datetime.fromisoformat(x[:-1]+"+00:00")-EPOCH)//dt.timedelta(minutes=1)

def stamp(x):
    return (EPOCH+dt.timedelta(minutes=x)).isoformat(timespec="minutes").replace("+00:00","Z")

def bounded_list(x,n):
    if not isinstance(x,list) or not 1<=len(x)<=n:
        raise ValueError("invalid list length")
    return x

def reconcile(x):
    obj(x,"start end minimums windows")
    start,end=minute(x["start"]),minute(x["end"])
    if not 0<end-start<=60*24*366:
        raise ValueError("assessment horizon must be positive and at most 366 days")
    minimums={}
    for m in bounded_list(x["minimums"],64):
        obj(m,"role minimum activation_limit_minutes")
        key=ident(m["role"])
        if key in minimums:
            raise ValueError("duplicate required role")
        minimums[key]=(whole(m["minimum"],1,64),whole(m["activation_limit_minutes"],0,1440))
    events=defaultdict(lambda:defaultdict(Counter))
    role_for_person={}
    seen=set()
    unusable=Counter()
    examined=0
    for w in bounded_list(x["windows"],25000):
        obj(w,"role person start end activation_minutes")
        role,person=ident(w["role"]),ident(w["person"])
        if role not in minimums:
            raise ValueError("window lists unknown role")
        identity=person.casefold()
        prev=role_for_person.setdefault(identity,role)
        if prev!=role:
            raise ValueError("one person cannot be assigned to multiple roles in one review")
        a,b=minute(w["start"]),minute(w["end"])
        if b<=a:
            raise ValueError("empty or reversed availability")
        lag=whole(w["activation_minutes"],0,1440)
        key=(role,identity,a,b,lag)
        if key in seen:
            raise ValueError("duplicate availability window")
        seen.add(key)
        a,b=max(a,start),min(b,end)
        if a>=b:
            continue
        examined+=1
        if lag>minimums[role][1]:
            unusable[role]+=1
            continue
        events[role][a][identity]+=1
        events[role][b][identity]-=1
    outputs=[]
    for role,(minimum,lag) in sorted(minimums.items()):
        role_events=events[role]
        cuts=sorted({start,end,*role_events})
        active={}
        gaps=[]
        for a,b in zip(cuts,cuts[1:]):
            for person,delta in role_events[a].items():
                n=active.get(person,0)+delta
                if n:
                    active[person]=n
                else:
                    active.pop(person,None)
            actual=len(active)
            if actual<minimum:
                if gaps and gaps[-1][1]==a and gaps[-1][2]==actual:
                    gaps[-1][1]=b
                else:
                    gaps.append([a,b,actual])
        outputs.append({"role":role,"minimum":minimum,"activation_limit_minutes":lag,
                        "slow_windows_excluded":unusable[role],
                        "understaffed_minutes":sum(b-a for a,b,_ in gaps),
                        "gaps":[{"start":stamp(a),"end":stamp(b),"available":n,"shortfall":minimum-n} for a,b,n in gaps]})
    return {"schema":"surge-window/v1","start":stamp(start),"end":stamp(end),
            "overlapping_windows_examined":examined,
            "roles":outputs,"has_gap":any(q["gaps"] for q in outputs)}

def main():
    ap=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    ap.add_argument("plan",type=Path)
    a=ap.parse_args()
    try:
        with a.plan.open("rb") as f:
            raw=f.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("input exceeds 8 MiB")
        result=reconcile(json.loads(raw.decode("utf-8"),object_pairs_hook=unique))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,RecursionError) as exc:
        print("SurgeWindow: "+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return int(result["has_gap"])

if __name__=="__main__":
    sys.exit(main())
