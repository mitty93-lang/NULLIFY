# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved privileged grant lifetimes without connecting to identity services."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path
def word(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",s):raise ValueError("invalid opaque ID")
    return s
def time(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",s):raise ValueError("invalid UTC minute")
    return datetime.fromisoformat(s[:-1]+"+00:00")
def shape(v,n):
    if not isinstance(v,dict) or set(v)!=set(n.split()):raise ValueError("unexpected fields")
def index(rows,fields):
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError("invalid row count")
    out={}
    for r in rows:
        shape(r,fields);k=word(r["grant"])
        if k in out:raise ValueError("duplicate grant")
        out[k]=r
    return out
def check(d,s,n):
    shape(d,"schema realm owner max_age max_duration approved revoked")
    shape(s,"schema realm captured active")
    if d["schema"]!="nullify.grant.policy/v1" or s["schema"]!="nullify.grant.snapshot/v1" or word(d["realm"])!=word(s["realm"]):raise ValueError("wrong schema or realm")
    owner=word(d["owner"]);age,duration=d["max_age"],d["max_duration"];captured=time(s["captured"])
    if captured>n or any(type(x) is not int or not 1<=x<=10080 for x in (age,duration)):raise ValueError("invalid policy bounds or capture time")
    approvals=index(d["approved"],"grant subject role approver start expires")
    active=index(s["active"],"grant subject role start expires")
    revoked=index(d["revoked"],"grant at")
    for k,x in approvals.items():
        word(x["subject"]);word(x["role"]);word(x["approver"])
        if x["approver"]==x["subject"] or not time(x["start"])<time(x["expires"])<=time(x["start"])+timedelta(minutes=duration):
            raise ValueError("invalid baseline approval authority or window")
    for k,r in revoked.items():
        if k not in approvals:raise ValueError("revocation references unapproved grant")
        time(r["at"])
    out=[];held=[]
    if n-captured>timedelta(minutes=age):held.append("stale_snapshot")
    for k,v in sorted(active.items()):
        subject=word(v["subject"]);role=word(v["role"]); start=time(v["start"]);end=None if v["expires"] is None else time(v["expires"])
        if start>captured or end is not None and end<=start:raise ValueError("impossible grant chronology")
        a=approvals.get(k); why=[]
        if end is None:why.append("standing_grant")
        elif end<=captured:why.append("expired_still_listed")
        if a is None:why.append("unapproved_grant")
        else:
            if (subject,role)!=(a["subject"],a["role"]):why.append("wrong_subject_or_role")
            if not time(a["start"])<=start<time(a["expires"]) or end is not None and end>time(a["expires"]):why.append("outside_approved_window")
            if time(a["expires"])<=n:why.append("approval_ended")
        if k in revoked and time(revoked[k]["at"])<=n:why.append("revoked_in_policy")
        if why:out.append(dict(grant=k,findings=why))
    return dict(realm=d["realm"],owner=owner,captured=s["captured"],held=held,grants=out,ready=not out and not held)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("input exceeds 4 MiB")
    return b
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("policy","snapshot"):p.add_argument(k,type=Path)
    p.add_argument("--policy-sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        b=read(a.policy)
        if not hmac.compare_digest(hashlib.sha256(b).hexdigest(),a.policy_sha256):raise ValueError("baseline pin mismatch")
        policy=parse(b);first=parse(read(a.snapshot));n=time(a.as_of);initial=check(policy,first,n);result=dict(initial=initial,ready=initial["ready"])
        if a.recheck:
            newer=parse(read(a.recheck));q=check(policy,newer,n)
            if time(newer["captured"])<=time(first["captured"]):raise ValueError("replay is not newer")
            not_present={r["grant"] for r in initial["grants"]}-{r["grant"] for r in newer["active"]}
            result.update(recheck=q,no_longer_listed=sorted(not_present) if not q["held"] else [],ready=q["ready"])
    except (ValueError,OSError,RecursionError,OverflowError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
