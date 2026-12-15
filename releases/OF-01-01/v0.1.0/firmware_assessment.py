# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare independently pinned firmware baselines and saved local observations."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
CONTROLS={
    "secure_boot":"Recheck authorized Secure Boot state and Setup Mode against the approved platform policy",
    "tpm_pcr":"Repeat the approved measurement export and review authorized boot changes",
    "firmware_inventory":"Reconcile approved component inventory and versions with vendor or internal records",
    "firmware_image":"Verify acquisition scope and independently authenticated reference; route discrepancies to platform security"
}
def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def word(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque identifier")
def pin(x):return field(x,r"[0-9a-f]{64}","expected lowercase SHA-256")
def day(x):return date.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def shape(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):raise ValueError("unexpected fields")
def audit(b,o,now):
    shape(b,"schema device authority approved_on expires_on controls");shape(o,"schema device observed_on controls")
    if b["schema"]!="nullify.firmware.baseline/v1" or o["schema"]!="nullify.firmware.observation/v1":raise ValueError("unsupported evidence schema")
    device=word(b["device"]);observed=word(o["device"]); authority=word(b["authority"])
    declared,expires,observed_on=day(b["approved_on"]),day(b["expires_on"]),day(o["observed_on"])
    if expires<=declared or observed_on>now:raise ValueError("invalid evidence dates")
    bc,oc=b["controls"],o["controls"]
    if not isinstance(bc,dict) or not isinstance(oc,dict) or bc.keys()!=CONTROLS.keys() or not oc.keys()<=CONTROLS.keys():raise ValueError("invalid control names")
    for r in bc.values():
        shape(r,"sha256 owner max_age_days");pin(r["sha256"]);word(r["owner"])
        if type(r["max_age_days"]) is not int or not 0<=r["max_age_days"]<=365:raise ValueError("invalid control freshness")
    for r in oc.values():
        shape(r,"sha256 recorded_on source");pin(r["sha256"]);word(r["source"])
        if day(r["recorded_on"])>observed_on:raise ValueError("control evidence dated after observation bundle")
    result=[]
    for key in sorted(CONTROLS):
        rule=bc[key]; r=oc.get(key)
        if device!=observed:status="wrong_device";action="Acquire or import evidence for the expected opaque device ID"
        elif not declared<=now<expires:status="baseline_outside_window";action="Obtain a currently approved independent baseline and pin"
        elif r is None:status="missing";action="Obtain the missing approved evidence export"
        elif r["source"]==authority:status="nonindependent_source";action="Separate baseline authority and acquisition evidence ownership"
        elif (now-day(r["recorded_on"])).days>rule["max_age_days"]:status="stale";action="Acquire a current approved evidence export"
        elif not hmac.compare_digest(rule["sha256"],r["sha256"]):status="mismatch";action=CONTROLS[key]
        else:status="match";action=None
        result.append(dict(control=key,status=status,owner=rule["owner"],action=action))
    return dict(schema="nullify.firmware.assessment/v1",as_of=now.isoformat(),device=device,baseline_authority=authority,observed_on=o["observed_on"],ready=all(r["status"]=="match" for r in result),controls=result)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(path):
    with path.open("rb") as f:raw=f.read(1048577)
    if len(raw)>1048576:raise ValueError("input exceeds 1 MiB")
    return raw
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("baseline",type=Path);p.add_argument("observation",type=Path);p.add_argument("--baseline-sha256",required=True);p.add_argument("--as-of",required=True)
    args=p.parse_args()
    try:
        baseline=read(args.baseline)
        if not hmac.compare_digest(hashlib.sha256(baseline).hexdigest(),pin(args.baseline_sha256)):raise ValueError("baseline pin mismatch")
        result=audit(json.loads(baseline.decode("utf-8"),object_pairs_hook=pairs),json.loads(read(args.observation).decode("utf-8"),object_pairs_hook=pairs),day(args.as_of))
    except (OSError,ValueError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(not result["ready"])
if __name__=="__main__":sys.exit(main())
