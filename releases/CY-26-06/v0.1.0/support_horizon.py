# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile installed defensive software releases against saved support commitments."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid UTC date")
    return date.fromisoformat(x)
def ver(x):
    if not isinstance(x,str) or not re.fullmatch(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}",x):raise ValueError("expected numeric major.minor.patch")
    return tuple(map(int,x.split(".")))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def rows(x):
    if not isinstance(x,list) or len(x)>10000:raise ValueError("invalid evidence list")
    return x
def review(p,s,now):
    shape(p,"schema portfolio action_horizon support")
    shape(s,"schema portfolio installed")
    if p["schema"]!="nullify.support.plan/v1" or s["schema"]!="nullify.support.installed/v1" or word(p["portfolio"])!=word(s["portfolio"]):raise ValueError("wrong portfolio scope")
    horizon=p["action_horizon"]
    if type(horizon) is not int or not 0<=horizon<=365:raise ValueError("invalid horizon")
    ranges={}
    for x in rows(p["support"]):
        shape(x,"tool channel min_version before_version supported_through owner commitment")
        k=(word(x["tool"]),word(x["channel"])); lo=ver(x["min_version"]);hi=ver(x["before_version"])
        if lo>=hi:raise ValueError("inverted version range")
        ranges.setdefault(k,[]).append((lo,hi,day(x["supported_through"]),word(x["owner"]),word(x["commitment"])))
    if not ranges:raise ValueError("no support ranges")
    for rr in ranges.values():
        rr.sort()
        for first,second in zip(rr,rr[1:]):
            if first[1]>second[0]:raise ValueError("ambiguous overlapping version support")
    out={};results=rows(s["installed"])
    if not results:raise ValueError("empty installed set")
    for x in results:
        shape(x,"asset tool channel version");tool=word(x["tool"]);channel=word(x["channel"])
        k=(word(x["asset"]),tool)
        if k in out:raise ValueError("duplicate installed tool")
        n=ver(x["version"])
        rr=ranges.get((tool,channel),[])
        match=next((r for r in rr if r[0]<=n<r[1]),None)
        if match is None:status="no_support_range"; owner=None; remaining=None
        else:
            _,_,through,owner,commit=match;remaining=(through-now).days
            status="support_ended" if remaining<0 else "renewal_review" if remaining<=horizon else "covered"
        out[k]=dict(asset=k[0],tool=tool,channel=channel,status=status,owner=owner,remaining_days=remaining)
        if match:out[k]["commitment"]=commit
    return dict(portfolio=p["portfolio"],as_of=now.isoformat(),results=[out[k] for k in sorted(out)],ready=all(x["status"]=="covered" for x in out.values()))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON field")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path);p.add_argument("snapshot",type=Path);p.add_argument("--sha256",required=True);p.add_argument("--as-of",required=True);a=p.parse_args()
    try:
        b=read(a.plan)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),a.sha256):raise ValueError("support plan pin mismatch")
        out=review(parse(b),parse(read(a.snapshot)),day(a.as_of))
    except (OSError,ValueError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
