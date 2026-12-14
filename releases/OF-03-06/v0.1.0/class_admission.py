# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile network admission and quarantine evidence against approved class policy."""
import argparse,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def keys(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque identifier")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def records(x,k):
    if not isinstance(x,list) or len(x)>25000:raise ValueError("invalid record list")
    d={}
    for r in x:
        keys(r,k)
        for v in r.values():label(v)
        if r["device"] in d:raise ValueError("duplicate device")
        d[r["device"]]=r
    return d
def review(x):
    keys(x,"revision rules approved receipts")
    revision=label(x["revision"]);rules=x["rules"]; actions={"allow","quarantine","deny"}
    if not isinstance(rules,dict) or not 1<=len(rules)<=128:raise ValueError("invalid class rules")
    for k,v in rules.items():
        label(k)
        if label(v) not in actions:raise ValueError("invalid class action")
    a=records(x["approved"],"device class_id")
    receipts=records(x["receipts"],"device revision action record")
    if not a:raise ValueError("empty approved inventory")
    if any(r["action"] not in actions for r in receipts.values()):raise ValueError("invalid observed action")
    out=[]
    for d in sorted(a.keys()|receipts.keys()):
        approved,r=a.get(d),receipts.get(d); expected=rules.get(approved["class_id"]) if approved else None
        if not approved:state="unregistered_device"
        elif expected is None:state="unclassified"
        elif not r:state="missing_evidence"
        elif r["revision"]!=revision:state="stale_policy"
        elif r["action"]!=expected:state="decision_mismatch"
        else:state="verified"
        out.append(dict(device=d,state=state,expected=expected,observed=r["action"] if r else None))
    return {"schema":"class-admission/v1","inventory_results":out,"holds":sum(r["state"]!="verified" for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("rollout",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().rollout.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=review(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(bool(o["holds"]))
    except (ValueError,OSError,RecursionError) as e:print("ClassAdmission: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
