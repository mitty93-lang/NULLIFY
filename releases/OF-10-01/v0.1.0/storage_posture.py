# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review normalized offline cloud-storage posture without contacting providers."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected evidence fields")
def index(seq,key,n):
    if not isinstance(seq,list) or len(seq)>20000:raise ValueError("invalid record population")
    out={}
    for x in seq:
        shape(x,n);k=word(x[key])
        if k in out:raise ValueError("duplicate record")
        out[k]=x
    return out
def mark(x):
    if x not in ("yes","no","unknown"):raise ValueError("invalid control value")
    return x
def review(p,s,now):
    shape(p,"schema estate revision max_age required")
    shape(s,"schema estate revision captured groups stores")
    if p["schema"]!="nullify.storage.approval/v1" or s["schema"]!="nullify.storage.snapshot/v1" or tuple(word(p[k]) for k in ("estate","revision"))!=tuple(word(s[k]) for k in ("estate","revision")):
        raise ValueError("wrong estate or revision")
    at=day(s["captured"]);age=p["max_age"]
    if at>now or type(age) is not int or not 0<=age<=365:raise ValueError("invalid age or capture")
    a=index(p["required"],"store","store owner group");g=index(s["groups"],"group","group block_public")
    o=index(s["stores"],"store","store group block_public encryption audit")
    if not a:raise ValueError("no approved stores")
    for r in a.values():word(r["owner"]);word(r["group"])
    for r in g.values():mark(r["block_public"])
    for r in o.values():
        word(r["group"]);mark(r["block_public"]);mark(r["encryption"]);mark(r["audit"])
        if r["group"] not in g:raise ValueError("store references absent group")
    results=[]
    for k in sorted(a.keys()|o.keys()):
        approved=a.get(k);observed=o.get(k);issues=[]
        if approved is None:issues.append("unapproved_store")
        elif observed is None:issues.append("missing_observation")
        else:
            group=observed["group"]
            if group!=approved["group"]:issues.append("group_mismatch")
            # Treat both policy layers as required to be explicit; do not infer provider-specific precedence.
            if g[group]["block_public"]!="yes":issues.append("group_public_block_unconfirmed")
            if observed["block_public"]!="yes":issues.append("store_public_block_unconfirmed")
            if observed["encryption"]!="yes":issues.append("encryption_unconfirmed")
            if observed["audit"]!="yes":issues.append("audit_unconfirmed")
        if (now-at).days>age:issues.append("stale_snapshot")
        if issues:results.append(dict(store=k,owner=approved["owner"] if approved else None,priority="high" if any("public" in q for q in issues) else "review",findings=issues))
    return dict(estate=p["estate"],revision=p["revision"],captured=s["captured"],findings=results,ready=not results)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON field")
    return d
def read(p):
    with p.open("rb") as f:raw=f.read(4194305)
    if len(raw)>4194304:raise ValueError("oversize evidence")
    return raw
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("approval","snapshot"):p.add_argument(k,type=Path)
    p.add_argument("--sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.approval)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.sha256):raise ValueError("approval pin mismatch")
        policy=parse(raw);s=parse(read(a.snapshot));t=day(a.as_of);old=review(policy,s,t);out=dict(initial=old,ready=old["ready"])
        if a.recheck:
            n=parse(read(a.recheck));new=review(policy,n,t)
            if day(n["captured"])<=day(s["captured"]):raise ValueError("recheck must be newer")
            out.update(recheck=new,ready=new["ready"])
    except (ValueError,OSError,TypeError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
