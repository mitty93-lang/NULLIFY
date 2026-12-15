# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved web application firewall rollout evidence without touching a firewall."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path

def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def time(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",x):raise ValueError("invalid UTC minute")
    return datetime.fromisoformat(x[:-1]+"+00:00")
def shape(x,m):
    if not isinstance(x,dict) or set(x)!=set(m.split()):raise ValueError("unexpected fields")
def index(rows,fields):
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError("invalid policy list")
    out={}
    for r in rows:
        shape(r,fields);k=word(r["service"])
        if k in out:raise ValueError("duplicate service")
        out[k]=r
    return out
def review(p,s,now):
    shape(p,"schema gateway revision max_age required")
    shape(s,"schema gateway revision captured observed")
    if p["schema"]!="nullify.waf.approval/v1" or s["schema"]!="nullify.waf.snapshot/v1" or tuple(word(p[k]) for k in ("gateway","revision"))!=tuple(word(s[k]) for k in ("gateway","revision")):
        raise ValueError("wrong rollout scope")
    age=p["max_age"];stamp=time(s["captured"])
    if type(age) is not int or not 1<=age<=10080 or stamp>now:raise ValueError("invalid freshness or future capture")
    a=index(p["required"],"service owner policy_revision");o=index(s["observed"],"service policy_revision installed_at mode allowed_case blocked_case tested_at exception_until exception_approval")
    if not a:raise ValueError("no required services")
    for r in a.values():word(r["owner"]);word(r["policy_revision"])
    for r in o.values():
        word(r["policy_revision"]);x=time(r["installed_at"]);y=time(r["tested_at"])
        if not x<=y<=stamp or r["mode"] not in ("enforce","monitor","disabled") or r["allowed_case"] not in ("pass","block","unknown") or r["blocked_case"] not in ("pass","block","unknown"):raise ValueError("invalid observation")
        expiry=r["exception_until"];approval=r["exception_approval"]
        if (expiry is None)!=(approval is None):raise ValueError("partial exception evidence")
        if expiry is not None:time(expiry);word(approval)
    result=[]
    for k in sorted(a.keys()|o.keys()):
        p0=a.get(k);r=o.get(k);issues=[];excepted=False
        if p0 is None:issues.append("unapproved_service")
        elif r is None:issues.append("missing_evidence")
        else:
            if r["policy_revision"]!=p0["policy_revision"]:issues.append("policy_revision_drift")
            if now-time(r["tested_at"])>timedelta(minutes=age) or now-stamp>timedelta(minutes=age):issues.append("stale_evidence")
            if r["mode"]!="enforce":
                excepted=r["mode"]=="monitor" and r["exception_until"] is not None and now<time(r["exception_until"])
                if not excepted:issues.append("enforcement_not_confirmed")
            if r["allowed_case"]!="pass":issues.append("allowed_control_not_confirmed")
            if r["blocked_case"]!="block":issues.append("blocked_control_not_confirmed")
        result.append(dict(service=k,owner=p0["owner"] if p0 else None,monitor_exception_recorded=excepted,findings=issues))
    return dict(gateway=p["gateway"],revision=p["revision"],results=result,ready=not any(v["findings"] or v["monitor_exception_recorded"] for v in result))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("approval",type=Path);p.add_argument("snapshot",type=Path)
    p.add_argument("--approval-sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.approval)
        if not re.fullmatch(r"[a-f0-9]{64}",a.approval_sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.approval_sha256):raise ValueError("approval pin mismatch")
        policy=parse(raw);old=parse(read(a.snapshot));now=time(a.as_of);initial=review(policy,old,now);result=dict(initial=initial,ready=initial["ready"])
        if a.recheck:
            new=parse(read(a.recheck));later=review(policy,new,now)
            if time(new["captured"])<=time(old["captured"]):raise ValueError("recheck must be newer")
            result.update(recheck=later,ready=later["ready"])
    except (ValueError,OSError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
