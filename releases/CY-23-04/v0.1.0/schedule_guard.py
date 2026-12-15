# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare saved family screen-time schedules with a pinned household policy."""
import argparse,hashlib,hmac,json,re,sys
from pathlib import Path
DAYS=["mon","tue","wed","thu","fri","sat","sun"]
WEEK=10080
def shape(x,s):
    if not isinstance(x,dict) or set(x)!=set(s.split()):raise ValueError("unexpected fields")
def token(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}",x):raise ValueError("invalid opaque profile or clock ID")
    return x
def minute(x,end=False):
    if end and x=="24:00":return 1440
    if not isinstance(x,str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]",x):raise ValueError("invalid local minute")
    h,m=map(int,x.split(":"));return 60*h+m
def grids(v):
    if not isinstance(v,dict) or not 1<=len(v)<=20:raise ValueError("invalid profiles")
    out={}
    for k,entries in sorted(v.items()):
        token(k)
        if not isinstance(entries,list) or len(entries)>500:raise ValueError("invalid windows")
        a=bytearray(WEEK)
        for row in entries:
            shape(row,"day start end")
            if row["day"] not in DAYS:raise ValueError("invalid weekday")
            base=DAYS.index(row["day"])*1440;start=minute(row["start"]);end=minute(row["end"],True)
            if start==end:raise ValueError("ambiguous equal endpoints; use 00:00 to 24:00 for all day")
            length=end-start if end>start else 1440-start+end
            for i in range(length):a[(base+start+i)%WEEK]=1
        out[k]=a
    return out
def show(i):return f"{i//60:02}:{i%60:02}"
def slots(flag):
    out=[]
    for d,day in enumerate(DAYS):
        row=flag[d*1440:(d+1)*1440];begin=None
        for i,v in enumerate([*row,0]):
            if v and begin is None:begin=i
            if not v and begin is not None:
                out.append(dict(day=day,start=show(begin),end=show(i)));begin=None
    return out
def review(b,o):
    shape(b,"schema clock profiles")
    shape(o,"schema clock profiles")
    if b["schema"]!="nullify.family.policy/v1" or o["schema"]!="nullify.family.snapshot/v1" or token(b["clock"])!=token(o["clock"]):raise ValueError("wrong schema or household clock basis")
    expected=grids(b["profiles"]);observed=grids(o["profiles"]);result=[]
    for p in sorted(expected.keys()|observed.keys()):
        if p not in expected or p not in observed:
            result.append(dict(profile=p,status="unknown_profile" if p not in expected else "missing_profile"))
            continue
        a,c=expected[p],observed[p]
        extra=[x and not y for x,y in zip(c,a)];missing=[x and not y for x,y in zip(a,c)]
        result.append(dict(profile=p,status="drift" if any(extra) or any(missing) else "match",extra_minutes=sum(extra),missing_minutes=sum(missing),extra_windows=slots(extra),missing_windows=slots(missing)))
    return dict(clock=b["clock"],profiles=result,ready=all(r["status"]=="match" for r in result))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(1048577)
    if len(b)>1048576:raise ValueError("input too large")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("policy",type=Path);p.add_argument("snapshot",type=Path);p.add_argument("--sha256",required=True);p.add_argument("--recheck",type=Path)
    a=p.parse_args()
    try:
        b=read(a.policy)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(a.sha256,hashlib.sha256(b).hexdigest()):raise ValueError("policy pin mismatch")
        s=read(a.snapshot);policy=parse(b);initial=review(policy,parse(s));r=dict(initial=initial,ready=initial["ready"])
        if a.recheck:
            n=read(a.recheck)
            if s==n:raise ValueError("identical evidence is not a recheck")
            after=review(policy,parse(n));r.update(recheck=after,ready=after["ready"])
    except (OSError,ValueError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(not r["ready"])
if __name__=="__main__":sys.exit(main())
