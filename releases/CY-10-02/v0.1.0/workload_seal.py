# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path

def valid(s,p):
    if not isinstance(s,str) or not re.fullmatch(p,s):raise ValueError("invalid identifier or format")
    return s
def uid(s):return valid(s,r"[A-Za-z0-9_.:-]{1,80}")
def sha(s):return valid(s,r"[a-f0-9]{64}")
def day(s):return date.fromisoformat(valid(s,r"[0-9]{4}-[0-9]{2}-[0-9]{2}"))
def num(n):
    if type(n) is not int or not 0<=n<=2**53-1:raise ValueError("invalid release sequence")
    return n
def shape(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("input exceeds 4 MiB")
    return b
def components(rows):
    if not isinstance(rows,list) or not 1<=len(rows)<=10000:raise ValueError("invalid dependency inventory")
    d={}
    for r in rows:
        shape(r,"dependency version sha256")
        k=uid(r["dependency"])
        if k in d:raise ValueError("duplicate dependency")
        d[k]=(uid(r["version"]),sha(r["sha256"]))
    return d
def assess(p,r,n):
    shape(p,"schema workload environment owner expires max_age floor releases")
    shape(r,"schema workload environment captured sequence image_sha256 dependencies")
    if p["schema"]!="nullify.workload.approval/v1" or r["schema"]!="nullify.workload.staging/v1":raise ValueError("unsupported schema")
    w=uid(p["workload"]);e=uid(p["environment"]);owner=uid(p["owner"])
    if (w,e)!=(uid(r["workload"]),uid(r["environment"])):raise ValueError("wrong workload or environment")
    seq=num(r["sequence"]);floor=num(p["floor"]);asof=day(r["captured"]);age=p["max_age"]
    if asof>n or type(age) is not int or not 0<=age<=365:raise ValueError("invalid freshness or future evidence")
    releases=p["releases"]; by_seq={}
    if not isinstance(releases,list) or not 1<=len(releases)<=100:raise ValueError("invalid approval releases")
    for x in releases:
        shape(x,"sequence image_sha256 dependencies")
        k=num(x["sequence"])
        if k in by_seq:raise ValueError("duplicate approved release")
        by_seq[k]=(sha(x["image_sha256"]),components(x["dependencies"]))
    seen=components(r["dependencies"]);img=sha(r["image_sha256"]); issues=[];details=[]
    if n>=day(p["expires"]):issues.append("approval_expired")
    if (n-asof).days>age:issues.append("stale_inventory")
    if seq<floor:issues.append("rollback_below_floor")
    if seq not in by_seq:issues.append("unapproved_release")
    else:
        expected_img,expected=by_seq[seq]
        if expected_img!=img:issues.append("image_digest_mismatch")
        for k in sorted(expected.keys()|seen.keys()):
            if k not in seen:s="missing_dependency"
            elif k not in expected:s="unexpected_dependency"
            elif seen[k][0]!=expected[k][0]:s="dependency_version_mismatch"
            elif seen[k][1]!=expected[k][1]:s="dependency_digest_mismatch"
            else:continue
            details.append(dict(dependency=k,finding=s))
    return dict(workload=w,environment=e,owner=owner,sequence=seq,issues=issues,dependency_findings=details,ready=not issues and not details,action=None if not issues and not details else "Hold staging; reconcile against the independent approval and export fresh approved-source inventory.")
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    cli=argparse.ArgumentParser(description="Verify saved workload admission evidence")
    for k in ("policy","staged"):cli.add_argument(k,type=Path)
    cli.add_argument("--policy-sha256",required=True);cli.add_argument("--as-of",required=True);a=cli.parse_args()
    try:
        raw=read(a.policy)
        if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),sha(a.policy_sha256)):raise ValueError("policy pin mismatch")
        out=assess(json.loads(raw,object_pairs_hook=pairs),json.loads(read(a.staged),object_pairs_hook=pairs),day(a.as_of))
    except (OSError,ValueError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
