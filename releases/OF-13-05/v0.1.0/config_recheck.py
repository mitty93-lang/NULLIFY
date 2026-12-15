# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved host-policy values against scoped pinned configuration requirements."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
def token(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(r,key,n):
    if not isinstance(r,list) or len(r)>10000:raise ValueError("invalid size")
    out={}
    for x in r:
        shape(x,n); k=token(x[key])
        if k in out:raise ValueError("duplicate record")
        out[k]=x
    return out
def val(x):
    if type(x) is bool:return x
    return token(x)
def same(x,y):return type(x) is type(y) and x==y
def check(p,s,t):
    shape(p,"schema device profile revision max_age requirements exceptions")
    shape(s,"schema device profile revision captured observations")
    expected=tuple(token(p[k]) for k in ("device","profile","revision"))
    if p["schema"]!="nullify.config.policy/v1" or s["schema"]!="nullify.config.snapshot/v1" or tuple(token(s[k]) for k in ("device","profile","revision"))!=expected:raise ValueError("wrong policy scope")
    req=index(p["requirements"],"control","control desired priority owner")
    ex=index(p["exceptions"],"control","control value approver expires")
    obs=index(s["observations"],"control","control effective source")
    age=p["max_age"];captured=day(s["captured"])
    if not req or not ex.keys()<=req.keys() or not obs.keys()<=req.keys() or type(age) is not int or not 0<=age<=365 or captured>t:
        raise ValueError("invalid policy baseline or capture")
    for r in req.values():
        val(r["desired"]);token(r["owner"])
        if r["priority"] not in ("critical","normal"):raise ValueError("invalid priority")
    for n,r in ex.items():
        val(r["value"]);day(r["expires"])
        if token(r["approver"])==req[n]["owner"]:raise ValueError("exception requires independent approver")
    for r in obs.values():val(r["effective"]);token(r["source"])
    output=[]
    for k,b in sorted(req.items()):
        o=obs.get(k);x=ex.get(k)
        if (t-captured).days>age:status="stale_snapshot"
        elif o is None:status="missing_evidence"
        elif same(o["effective"],b["desired"]):status="match"
        elif x is not None and same(o["effective"],x["value"]):status="accepted_exception" if t<day(x["expires"]) else "expired_exception"
        else:status="configuration_drift"
        output.append(dict(control=k,priority=b["priority"],owner=b["owner"],status=status))
    output.sort(key=lambda a:(a["priority"]!="critical",a["control"]))
    return dict(device=p["device"],captured=s["captured"],results=output,ready=all(r["status"] in ("match","accepted_exception") for r in output))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize input")
    return b
def parse(x):return json.loads(x,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("policy","snapshot"):p.add_argument(k,type=Path)
    p.add_argument("--policy-sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.policy)
        if not re.fullmatch(r"[a-f0-9]{64}",a.policy_sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.policy_sha256):raise ValueError("bad baseline pin")
        b=parse(raw);old=parse(read(a.snapshot));now=day(a.as_of);first=check(b,old,now);report=dict(initial=first,ready=first["ready"])
        if a.recheck:
            new=parse(read(a.recheck));later=check(b,new,now)
            if day(new["captured"])<=day(old["captured"]):raise ValueError("recheck not newer")
            findings={x["control"] for x in first["results"] if x["status"] not in ("match","accepted_exception")}
            report.update(recheck=later,ready=later["ready"],remediated=sorted(x["control"] for x in later["results"] if x["status"]=="match" and x["control"] in findings))
    except (ValueError,OSError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(report,sort_keys=True));return int(not report["ready"])
if __name__=="__main__":sys.exit(main())
