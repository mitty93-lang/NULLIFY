# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved OEM lifecycle coverage across required product variants."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date,timedelta
from pathlib import Path
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(x,n):
    if not isinstance(x,list) or len(x)>20000:raise ValueError("invalid variant list")
    out={}
    for r in x:
        shape(r,n);k=(label(r["model"]),label(r["channel"]))
        if k in out:raise ValueError("duplicate product/channel")
        out[k]=r
    return out
def review(p,s,t):
    shape(p,"schema product approval required")
    shape(s,"schema product approval observed")
    if p["schema"]!="nullify.oem.plan/v1" or s["schema"]!="nullify.oem.handoff/v1" or tuple(label(p[k]) for k in ("product","approval"))!=tuple(label(s[k]) for k in ("product","approval")):raise ValueError("wrong product or approval")
    expected=index(p["required"],"model channel revision owner minimum_remaining_days recovery_max_age")
    actual=index(s["observed"],"model channel revision owner supported_through recovery_tested recovery_pass receipt")
    if not expected:raise ValueError("no required product variants")
    for r in expected.values():
        label(r["revision"]);label(r["owner"])
        if any(type(r[x]) is not int or not 0<=r[x]<=3650 for x in ("minimum_remaining_days","recovery_max_age")):raise ValueError("invalid policy bounds")
    for r in actual.values():
        label(r["revision"]);label(r["owner"]);label(r["receipt"]);day(r["supported_through"])
        if type(r["recovery_pass"]) is not bool or day(r["recovery_tested"])>t:raise ValueError("invalid recovery evidence")
    out=[]
    for k in sorted(expected.keys()|actual.keys()):
        a=expected.get(k);b=actual.get(k);issues=[]
        if a is None:issues.append("out_of_scope_variant")
        elif b is None:issues.append("missing_handoff")
        else:
            if a["revision"]!=b["revision"]:issues.append("wrong_revision")
            if a["owner"]!=b["owner"]:issues.append("wrong_support_owner")
            if day(b["supported_through"])<t:issues.append("support_ended")
            elif day(b["supported_through"])-t<timedelta(days=a["minimum_remaining_days"]):issues.append("support_window_too_short")
            if t-day(b["recovery_tested"])>timedelta(days=a["recovery_max_age"]):issues.append("stale_recovery_evidence")
            if not b["recovery_pass"]:issues.append("failed_recovery_evidence")
        out.append(dict(model=k[0],channel=k[1],owner=a["owner"] if a else None,findings=issues))
    return dict(product=p["product"],approval=p["approval"],results=out,ready=not any(r["findings"] for r in out))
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
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan",type=Path);p.add_argument("handoff",type=Path)
    p.add_argument("--plan-sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        b=read(a.plan);x=read(a.handoff)
        if not re.fullmatch(r"[a-f0-9]{64}",a.plan_sha256) or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),a.plan_sha256):raise ValueError("plan pin mismatch")
        plan=parse(b);t=day(a.as_of);first=review(plan,parse(x),t);out=dict(initial=first,ready=first["ready"])
        if a.recheck:
            updated=read(a.recheck)
            if x==updated:raise ValueError("identical handoff")
            latest=review(plan,parse(updated),t);out.update(recheck=latest,ready=latest["ready"])
    except (ValueError,OSError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
