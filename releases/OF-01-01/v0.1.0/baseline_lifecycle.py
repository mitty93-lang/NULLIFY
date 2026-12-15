# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Audit independent baseline approval, supersession, and controlled retest."""
import argparse,hashlib,hmac,json,re,subprocess,sys
from datetime import date
from pathlib import Path
def read(p,pin=None):
    with p.open("rb") as f:b=f.read(1048577)
    if len(b)>1048576:raise ValueError("input exceeds 1 MiB")
    if pin is not None and not hmac.compare_digest(hashlib.sha256(b).hexdigest(),pin):raise ValueError("pin mismatch")
    def pairs(p):
        d=dict(p)
        if len(d)!=len(p):raise ValueError("duplicate field")
        return d
    return json.loads(b.decode(),object_pairs_hook=pairs)
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def day(x):
    if not isinstance(x,str):raise ValueError("invalid date")
    d=date.fromisoformat(x)
    if d.isoformat()!=x:raise ValueError("invalid date")
    return d
def sha(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-f0-9]{64}",x):raise ValueError("invalid digest")
    return x
def shape(x,fields):
    if not isinstance(x,dict) or set(x)!=set(fields.split()):raise ValueError("unexpected fields")
def lifecycle(r,b,now,pin):
    shape(r,"schema device events")
    if r["schema"]!="nullify.baseline.lifecycle/v1" or ident(r["device"])!=b.get("device") or not isinstance(r["events"],list) or not 1<=len(r["events"])<=10000:
        raise ValueError("invalid baseline lifecycle register")
    active=None; seen=set(); previous=None
    for e in r["events"]:
        shape(e,"kind effective baseline_sha256 custody reviewer")
        digest=sha(e["baseline_sha256"]); effective=day(e["effective"])
        if previous is not None and effective<previous:raise ValueError("lifecycle dates must be ordered")
        previous=effective
        if effective>now or ident(e["custody"])==ident(e["reviewer"]):raise ValueError("future action or nonindependent reviewer")
        if e["kind"]=="approve":
            if digest in seen:raise ValueError("baseline pin must not be reapproved")
            seen.add(digest);active=e
        elif e["kind"]=="revoke":
            if active is None or active["baseline_sha256"]!=digest:raise ValueError("only active baseline may be revoked")
            active=None
        else:raise ValueError("unsupported lifecycle event")
    if active is None:raise ValueError("no active approved baseline")
    if active["baseline_sha256"]!=pin:raise ValueError("baseline superseded or not approved")
    if active["custody"]!=b.get("authority") or active["effective"]!=b.get("approved_on"):
        raise ValueError("baseline custodian or approval date does not match")
    return dict(custody=active["custody"],reviewer=active["reviewer"],effective=active["effective"])
def assess(path,pin,args):
    script=Path(__file__).resolve().with_name("firmware_assessment.py")
    rr=subprocess.run([sys.executable,"-I",str(script),str(args.baseline),str(path),"--baseline-sha256",pin,"--as-of",args.as_of],capture_output=True,text=True,timeout=30)
    if rr.returncode not in (0,1):raise ValueError("underlying assessment rejected evidence")
    return json.loads(rr.stdout)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("register","baseline","observation"):p.add_argument(k,type=Path)
    p.add_argument("--retest",type=Path)
    for k in ("register-sha256","baseline-sha256","as-of"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    try:
        pin=sha(a.baseline_sha256); reg=read(a.register,sha(a.register_sha256)); b=read(a.baseline,pin)
        active=lifecycle(reg,b,day(a.as_of),pin)
        original=assess(a.observation,pin,a)
        result=dict(baseline_approval=active,assessment=original,ready=original["ready"],retest_closed=[],retest_open=[])
        if a.retest:
            newer=assess(a.retest,pin,a)
            if day(newer["observed_on"])<=day(original["observed_on"]):raise ValueError("retest must be from a later observation date")
            closed=[];open_=[]
            old={r["control"]:r["status"] for r in original["controls"]}
            fresh=read(a.retest)["controls"]
            for row in newer["controls"]:
                key=row["control"]
                valid=row["status"]=="match" and day(fresh[key]["recorded_on"])>day(original["observed_on"])
                if old[key]!="match":
                    (closed if valid else open_).append(key)
                elif row["status"]!="match":open_.append(key)
            result.update(retest_assessment=newer,retest_closed=closed,retest_open=open_,ready=newer["ready"] and not open_)
    except (ValueError,OSError,RecursionError,subprocess.SubprocessError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
