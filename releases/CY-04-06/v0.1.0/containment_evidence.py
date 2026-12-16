# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved identity containment evidence without touching sessions."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path
def name(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def clock(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",x):raise ValueError("invalid UTC minute")
    return datetime.fromisoformat(x[:-1]+"+00:00")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(x,n):
    if not isinstance(x,list) or len(x)>20000:raise ValueError("invalid batch")
    d={}
    for r in x:
        shape(r,n);k=name(r["case"])
        if k in d:raise ValueError("duplicate case")
        d[k]=r
    return d
def audit(p,s,now):
    shape(p,"schema realm revision max_age cases")
    shape(s,"schema realm revision captured verifications")
    if p["schema"]!="nullify.identity.containment/v1" or s["schema"]!="nullify.identity.verification/v1" or tuple(name(p[k]) for k in ("realm","revision"))!=tuple(name(s[k]) for k in ("realm","revision")):raise ValueError("wrong realm or revision")
    at=clock(s["captured"]);age=p["max_age"]
    if at>now or type(age) is not int or not 1<=age<=10080:raise ValueError("invalid capture window")
    rules=index(p["cases"],"case responsible expected_cutoff required_sources")
    obs=index(s["verifications"],"case evaluated_at cutoff sources residual_count")
    if not rules or not obs.keys()<=rules.keys():raise ValueError("missing scoped cases or unexpected verification")
    def sources(x):
        if not isinstance(x,list) or len(x)>100:raise ValueError("invalid coverage list")
        y={name(k) for k in x}
        if len(y)!=len(x):raise ValueError("duplicate coverage source")
        return y
    found=[]
    for k,r in sorted(rules.items()):
        due=clock(r["expected_cutoff"]);owner=name(r["responsible"]);wanted=sources(r["required_sources"])
        if not wanted or due>at:raise ValueError("invalid required verification scope")
        x=obs.get(k);issues=[]
        if now-at>timedelta(minutes=age):issues.append("capture_stale")
        if x is None:issues.append("verification_missing")
        else:
            t=clock(x["evaluated_at"]);cutoff=clock(x["cutoff"]);actual=sources(x["sources"]);res=x["residual_count"]
            if not cutoff<=t<=at or type(res) is not int or not 0<=res<=1000000:raise ValueError("invalid observation clock or count")
            if cutoff!=due:issues.append("wrong_revocation_cutoff")
            if now-t>timedelta(minutes=age):issues.append("verification_stale")
            if actual!=wanted:issues.append("source_coverage_incomplete_or_unexpected")
            if res:issues.append("residual_activity_reported")
        found.append(dict(case=k,responsible=owner,findings=issues))
    return dict(realm=p["realm"],captured=s["captured"],results=found,ready=not any(x["findings"] for x in found))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize evidence")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("policy",type=Path);p.add_argument("snapshot",type=Path)
    p.add_argument("--sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.policy)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.sha256):raise ValueError("policy pin mismatch")
        p0=parse(raw);s=parse(read(a.snapshot));t=clock(a.as_of);first=audit(p0,s,t);out=dict(initial=first,ready=first["ready"])
        if a.recheck:
            n=parse(read(a.recheck));later=audit(p0,n,t)
            if clock(n["captured"])<=clock(s["captured"]):raise ValueError("recheck is not newer")
            out.update(recheck=later,ready=later["ready"])
    except (OSError,ValueError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
