# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile independently issued confidential workload verification receipts."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path

def fmt(x,p):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError("invalid evidence field")
    return x
def name(x):return fmt(x,r"[A-Za-z0-9_.:-]{1,80}")
def sha(x):return fmt(x,r"[a-f0-9]{64}")
def clock(x):return datetime.fromisoformat(fmt(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z")[:-1]+"+00:00")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected evidence keys")
def integer(x,max_):
    if type(x) is not int or not 0<=x<=max_:raise ValueError("invalid bounded integer")
    return x
def index(seq,keys):
    if not isinstance(seq,list) or len(seq)>10000:raise ValueError("invalid row count")
    result={}
    for r in seq:
        shape(r,keys);k=name(r["workload"])
        if k in result:raise ValueError("duplicate workload")
        result[k]=r
    return result
def check(b,s,now):
    shape(b,"schema deployment expires max_age workloads")
    shape(s,"schema deployment captured receipts")
    if b["schema"]!="nullify.tee.policy/v1" or s["schema"]!="nullify.tee.receipts/v1" or name(b["deployment"])!=name(s["deployment"]):raise ValueError("wrong deployment or schema")
    expiry=clock(b["expires"]);captured=clock(s["captured"]);age=integer(b["max_age"],10080)
    if captured>now:raise ValueError("future capture")
    rules=index(b["workloads"],"workload measurement verifier minimum_tcb owner")
    receipts=index(s["receipts"],"workload measurement verifier tcb verified_at verdict report_id")
    if not rules:raise ValueError("no approved workloads")
    seen=set()
    for x in rules.values():
        sha(x["measurement"]);name(x["verifier"]);name(x["owner"]);integer(x["minimum_tcb"],2**32-1)
    for r in receipts.values():
        key=name(r["report_id"]);sha(r["measurement"]);name(r["verifier"]);integer(r["tcb"],2**32-1)
        if key in seen or r["verdict"] not in ("valid","invalid","unknown") or clock(r["verified_at"])>captured:raise ValueError("replayed receipt or invalid chronology")
        seen.add(key)
    rows=[]
    for k in sorted(rules.keys()|receipts.keys()):
        b0=rules.get(k);r=receipts.get(k);issues=[]
        if b0 is None:issues.append("unapproved_workload")
        elif r is None:issues.append("missing_receipt")
        else:
            if r["verifier"]!=b0["verifier"]:issues.append("unapproved_verifier")
            if r["verdict"]!="valid":issues.append("verifier_did_not_validate")
            if not hmac.compare_digest(b0["measurement"],r["measurement"]):issues.append("measurement_mismatch")
            if r["tcb"]<b0["minimum_tcb"]:issues.append("tcb_below_floor")
            if now-clock(r["verified_at"])>timedelta(minutes=age):issues.append("stale_receipt")
        if issues:rows.append(dict(workload=k,owner=b0["owner"] if b0 else None,findings=issues))
    held=[]
    if now>=expiry:held.append("expired_policy")
    if now-captured>timedelta(minutes=age):held.append("stale_snapshot")
    return dict(deployment=b["deployment"],captured=s["captured"],findings=rows,held=held,ready=not rows and not held)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p,expected):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304 or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),sha(expected)):raise ValueError("oversize or incorrect file pin")
    return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("policy","receipts"):p.add_argument(k,type=Path)
    for k in ("policy-sha256","receipts-sha256","as-of"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:out=check(read(a.policy,a.policy_sha256),read(a.receipts,a.receipts_sha256),clock(a.as_of))
    except (ValueError,OSError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
