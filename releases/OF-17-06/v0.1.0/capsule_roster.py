# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Gate embedded fleet onboarding using inert enrollment and update evidence."""
import argparse,collections,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque identifier")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate input field")
        d[k]=v
    return d
def index(rows,keys):
    if not isinstance(rows,list) or len(rows)>20000:raise ValueError("invalid list size")
    found={}
    for r in rows:
        fields(r,keys)
        if any(not isinstance(v,str) for v in r.values()):raise ValueError("IDs must be strings")
        for v in r.values():ident(v)
        k=r["device"]
        if k in found:raise ValueError("duplicate device")
        found[k]=r
    return found
def check(x):
    fields(x,"inventory enrollment updates")
    a=index(x["inventory"],"device cohort required_update")
    e=index(x["enrollment"],"device identity receipt")
    u=index(x["updates"],"device applied_update receipt")
    if not a:raise ValueError("inventory is empty")
    duplication=collections.Counter(row["identity"].casefold() for row in e.values())
    out=[]
    for k in sorted(a.keys()|e.keys()|u.keys()):
        approved,enrolled,updated=a.get(k),e.get(k),u.get(k)
        reasons=[]
        if not approved:reasons.append("unregistered_device")
        if not enrolled:reasons.append("missing_enrollment")
        elif duplication[enrolled["identity"].casefold()]>1:reasons.append("enrollment_identity_collision")
        if not updated:reasons.append("missing_update_evidence")
        elif approved and updated["applied_update"]!=approved["required_update"]:reasons.append("update_policy_mismatch")
        out.append(dict(device=k,cohort=approved["cohort"] if approved else None,holds=reasons))
    return {"schema":"capsule-roster/v1","devices":out,"accepted":not any(r["holds"] for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("roster",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().roster.open("rb") as f:b=f.read(8388609)
        if len(b)>8388608:raise ValueError("input too large")
        o=check(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(not o["accepted"])
    except (ValueError,OSError,RecursionError) as e:print("CapsuleRoster: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
