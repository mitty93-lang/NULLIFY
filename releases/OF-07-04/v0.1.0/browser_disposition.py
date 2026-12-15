# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review offline web-filtering and isolation disposition receipts."""
import argparse,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
ACTIONS={"allow","isolate","block"}
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}",x):raise ValueError("invalid opaque label")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def indexed(items,keys):
    if not isinstance(items,list) or len(items)>20000:raise ValueError("invalid record count")
    out={}
    for r in items:
        fields(r,keys);k=(label(r["cohort"]),label(r["category"]))
        if k in out:raise ValueError("duplicate cohort/category")
        out[k]=r
    return out
def check(x):
    fields(x,"revision requirements receipts")
    rev=label(x["revision"])
    required=indexed(x["requirements"],"cohort category action minimum_samples")
    observed=indexed(x["receipts"],"cohort category revision counts")
    if not required or observed.keys()-required.keys():raise ValueError("unknown scope or empty policy")
    out=[]
    for k,r in sorted(required.items()):
        expected=label(r["action"]);n=r["minimum_samples"]
        if expected not in ACTIONS or type(n) is not int or not 1<=n<=10**9:raise ValueError("invalid policy")
        evidence=observed.get(k)
        samples=bad=0
        if not evidence:state="missing"
        else:
            version=label(evidence["revision"]); counts=evidence["counts"]
            if not isinstance(counts,dict) or set(counts)!=ACTIONS or any(type(v) is not int or not 0<=v<=10**9 for v in counts.values()):
                raise ValueError("invalid aggregate outcome counts")
            samples=sum(counts.values());bad=samples-counts[expected]
            state="stale_policy" if version!=rev else "unexpected_disposition" if bad else "insufficient_samples" if samples<n else "accepted"
        out.append(dict(cohort=k[0],category=k[1],expected=expected,samples=samples,wrong=bad,status=state))
    return {"schema":"browser-disposition/v1","review":out,"held":sum(r["status"]!="accepted" for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("batch",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().batch.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=check(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (ValueError,OSError,RecursionError) as e:print("BrowserDisposition: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
