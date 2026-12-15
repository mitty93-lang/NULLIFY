# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved identity lifecycle outcomes against a pinned identity plan."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(x,n):
    if not isinstance(x,list) or len(x)>10000:raise ValueError("invalid batch")
    out={}
    for r in x:
        shape(r,n);k=word(r["subject"])
        if k in out:raise ValueError("duplicate subject")
        out[k]=r
    return out
def roles(x):
    if not isinstance(x,list) or len(x)>100:raise ValueError("invalid role list")
    v={word(r) for r in x}
    if len(v)!=len(x):raise ValueError("duplicate role")
    return v
def check(p,s,t):
    shape(p,"schema realm batch requirements")
    shape(s,"schema realm batch captured observations")
    if p["schema"]!="nullify.lifecycle.batch/v1" or s["schema"]!="nullify.lifecycle.snapshot/v1" or tuple(word(p[k]) for k in ("realm","batch"))!=tuple(word(s[k]) for k in ("realm","batch")):raise ValueError("wrong realm or batch")
    n=day(s["captured"])
    if n>t:raise ValueError("future snapshot")
    policy=index(p["requirements"],"subject action owner effective due approved_roles prior_roles")
    obs=index(s["observations"],"subject enabled observed_roles")
    if not policy or not obs.keys()<=policy.keys():raise ValueError("no scope or unapproved subject")
    for x in obs.values():
        roles(x["observed_roles"])
        if type(x["enabled"]) is not bool:raise ValueError("enabled must be Boolean")
    rows=[]
    for k,r in sorted(policy.items()):
        typ=r["action"];owner=word(r["owner"]);start=day(r["effective"]);due=day(r["due"]);expected=roles(r["approved_roles"]);prior=roles(r["prior_roles"])
        if typ not in ("join","move","leave") or start>due or typ=="leave" and expected or typ=="join" and prior or typ=="move" and not prior:
            raise ValueError("invalid transition plan")
        x=obs.get(k);issues=[];status="holding" if t>=due else "pending"
        if start>t:status="scheduled"
        elif n<start:
            if t>=due:issues.append("only_pretransition_evidence")
        elif x is None:
            if t>=due:issues.append("missing_state")
        else:
            current=roles(x["observed_roles"])
            if typ=="leave":
                if x["enabled"] and t>=due:issues.append("leaver_still_enabled")
                if current and t>=due:issues.append("leaver_memberships_remaining")
                if not x["enabled"] and not current:status="complete"
            else:
                if current-expected:
                    issues.append("unapproved_memberships")
                    if typ=="move" and (prior-expected)&current:issues.append("prior_roles_remaining")
                if not x["enabled"] and t>=due:issues.append("not_enabled")
                if expected-current and t>=due:issues.append("required_roles_missing")
                if x["enabled"] and current==expected:status="complete"
        if issues:status="attention"
        rows.append(dict(subject=k,owner=owner,action=typ,status=status,findings=issues))
    return dict(batch=p["batch"],captured=s["captured"],rows=rows,ready=not any(x["findings"] for x in rows))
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
    q=argparse.ArgumentParser(description=__doc__);q.add_argument("policy",type=Path);q.add_argument("snapshot",type=Path)
    q.add_argument("--sha256",required=True);q.add_argument("--as-of",required=True);q.add_argument("--recheck",type=Path);a=q.parse_args()
    try:
        raw=read(a.policy)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.sha256):raise ValueError("policy pin mismatch")
        b=parse(raw);s=parse(read(a.snapshot));now=day(a.as_of);first=check(b,s,now);out=dict(initial=first,ready=first["ready"])
        if a.recheck:
            n=parse(read(a.recheck));r=check(b,n,now)
            if day(n["captured"])<=day(s["captured"]):raise ValueError("recheck must be newer")
            out.update(recheck=r,ready=r["ready"])
    except (ValueError,OSError,TypeError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
