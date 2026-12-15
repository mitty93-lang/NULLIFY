# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved directory recovery evidence against an independently pinned baseline."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid UTC date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def rows(x):
    if not isinstance(x,list) or not 1<=len(x)<=20000:raise ValueError("invalid object list")
    d={}
    for r in x:
        shape(r,"id kind enabled references")
        k=word(r["id"]);refs=r["references"]
        if k in d or r["kind"] not in ("person","group","service") or type(r["enabled"]) is not bool:raise ValueError("invalid object")
        if not isinstance(refs,list) or len(refs)>1000:raise ValueError("invalid references")
        names={word(i) for i in refs}
        if len(names)!=len(refs) or k in names:raise ValueError("duplicate or self reference")
        d[k]=(r["kind"],r["enabled"],names)
    if sum(len(v[2]) for v in d.values())>200000:raise ValueError("too many references")
    return d
def audit(m,r,now):
    shape(m,"schema realm checkpoint owner valid_through max_age objects")
    shape(r,"schema realm checkpoint captured objects")
    if m["schema"]!="nullify.directory.approval/v1" or r["schema"]!="nullify.directory.restore/v1":raise ValueError("unsupported schema")
    scope=(word(m["realm"]),word(m["checkpoint"]))
    if scope!=(word(r["realm"]),word(r["checkpoint"])):raise ValueError("wrong directory or recovery checkpoint")
    a=rows(m["objects"]);seen=rows(r["objects"]);captured=day(r["captured"]);owner=word(m["owner"]);n=m["max_age"]
    if type(n) is not int or not 0<=n<=365 or captured>now:raise ValueError("invalid freshness or future capture")
    if any(v[2]-a.keys() for v in a.values()):raise ValueError("baseline has unresolved references")
    held=[]
    if now>day(m["valid_through"]):held.append("baseline_expired")
    if (now-captured).days>n:held.append("stale_snapshot")
    found=[]
    for k in sorted(a.keys()|seen.keys()):
        b=a.get(k); c=seen.get(k);issues=[]
        if not b:issues.append("unexpected_object")
        if not c:issues.append("missing_object")
        if b and c:
            if b[0]!=c[0]:issues.append("wrong_kind")
            if b[1]!=c[1]:issues.append("enabled_state_drift")
            if b[2]-c[2]:issues.append("missing_references")
            if c[2]-b[2]:issues.append("unexpected_references")
        if c and c[2]-seen.keys():issues.append("dangling_references")
        if issues:found.append(dict(id=k,findings=issues))
    return dict(realm=scope[0],checkpoint=scope[1],captured=r["captured"],owner=owner,held=held,findings=found,ready=not held and not found)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("snapshot exceeds 4 MiB")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ("baseline","restored"):cli.add_argument(k,type=Path)
    cli.add_argument("--baseline-sha256",required=True);cli.add_argument("--as-of",required=True);cli.add_argument("--recheck",type=Path);a=cli.parse_args()
    try:
        raw=read(a.baseline)
        if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.baseline_sha256):raise ValueError("baseline pin mismatch")
        b=parse(raw);r=parse(read(a.restored));t=day(a.as_of);old=audit(b,r,t);output=dict(initial=old,ready=old["ready"])
        if a.recheck:
            later=parse(read(a.recheck));result=audit(b,later,t)
            if day(later["captured"])<=day(r["captured"]):raise ValueError("recheck is not newer")
            output.update(recheck=result,ready=result["ready"])
    except (OSError,ValueError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(output,sort_keys=True));return int(not output["ready"])
if __name__=="__main__":sys.exit(main())
