# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Join saved boot policy and TPM measurement receipts for a rollout cohort."""
import argparse,hashlib,hmac,json,os,re,stat,sys,tempfile,runpy
from datetime import date
from pathlib import Path
HERE=Path(__file__).resolve().parent
boot=runpy.run_path(str(HERE/"bootcheck.py"))
pcr=runpy.run_path(str(HERE/"pcrbaseline.py"))
def open_data(p,n):
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("expected regular file")
        b=f.read(n+1)
    if len(b)>n:raise ValueError("oversize file")
    return b
def pair(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate key")
    return d
def parse(b):return json.loads(b,object_pairs_hook=pair)
def key(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}",s):raise ValueError("invalid device or rollout ID")
    return s
def day(s):
    if not isinstance(s,str) or len(s)!=10:raise ValueError("invalid date")
    return date.fromisoformat(s)
def pin(s):
    if not isinstance(s,str) or not re.fullmatch(r"[a-f0-9]{64}",s):raise ValueError("invalid SHA-256")
    return s
def shape(d,n):
    if not isinstance(d,dict) or set(d)!=set(n.split()):raise ValueError("unexpected fields")
def audit(b,r,root,now):
    shape(b,"schema rollout expires max_age devices")
    shape(r,"schema rollout observations")
    if b["schema"]!="nullify.boot.baseline/v1" or r["schema"]!="nullify.boot.cohort/v1" or key(b["rollout"])!=key(r["rollout"]):raise ValueError("wrong rollout scope or schema")
    age=b["max_age"];expiry=day(b["expires"]);devices=b["devices"];obs=r["observations"]
    if type(age) is not int or not 0<=age<=365 or not isinstance(devices,dict) or not isinstance(obs,dict) or not 1<=len(devices)<=256 or len(obs)>256:raise ValueError("invalid cohort or freshness")
    findings=[]
    for d in sorted(devices.keys()|obs.keys()):
        key(d); rule=devices.get(d); receipt=obs.get(d)
        if rule is not None:
            shape(rule,"owner baseline_pcr_sha256");key(rule["owner"]);pin(rule["baseline_pcr_sha256"])
        if receipt is not None:
            shape(receipt,"device captured baseline_pcr_sha256 observation_pcr_sha256 secure_boot_sha256 setup_mode_sha256")
            key(receipt["device"]);captured=day(receipt["captured"])
            for name in ("baseline_pcr_sha256","observation_pcr_sha256","secure_boot_sha256","setup_mode_sha256"):pin(receipt[name])
            if captured>now:raise ValueError("future observation")
        row=dict(device=d,owner=rule["owner"] if rule else None)
        if rule is None:row["status"]="not_enrolled"
        elif receipt is None:row["status"]="missing_receipt"
        elif receipt["device"]!=d:row["status"]="wrong_device"
        elif expiry<=now or (now-captured).days>age:row["status"]="stale"
        elif receipt["baseline_pcr_sha256"]!=rule["baseline_pcr_sha256"]:row["status"]="wrong_baseline"
        else:
            src=root/d
            if src.is_symlink():raise ValueError("device folder must not be a link")
            names={"baseline-pcr.txt":"baseline_pcr_sha256","observed-pcr.txt":"observation_pcr_sha256","SecureBoot-"+boot["GUID"]:"secure_boot_sha256","SetupMode-"+boot["GUID"]:"setup_mode_sha256"}
            try:
                raw={name:open_data(src/name,131072) for name in names}
            except FileNotFoundError:row["status"]="missing_file"
            else:
                if any(not hmac.compare_digest(hashlib.sha256(raw[n]).hexdigest(),receipt[k]) for n,k in names.items()):row["status"]="evidence_digest_mismatch"
                else:
                    with tempfile.TemporaryDirectory() as dtemp:
                        tmp=Path(dtemp)
                        for n,v in raw.items():(tmp/n).write_bytes(v)
                        rc,flags=boot["assess"](tmp)
                        measurements=pcr["compare"](pcr["load"](tmp/"baseline-pcr.txt"),pcr["load"](tmp/"observed-pcr.txt"))
                    row.update(boot=flags["status"],pcrs=measurements,status="match" if rc==0 and all(x["status"]=="match" for x in measurements) else "control_review")
        findings.append(row)
    return dict(rollout=b["rollout"],devices=findings,ready=all(x["status"]=="match" for x in findings))
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    cli=argparse.ArgumentParser(description=__doc__)
    for n in ("baseline","receipts","evidence"):cli.add_argument(n,type=Path)
    cli.add_argument("--baseline-sha256",required=True);cli.add_argument("--as-of",required=True);a=cli.parse_args()
    try:
        b=open_data(a.baseline,1048576)
        if not hmac.compare_digest(hashlib.sha256(b).hexdigest(),pin(a.baseline_sha256)):raise ValueError("detached baseline pin mismatch")
        out=audit(parse(b),parse(open_data(a.receipts,1048576)),a.evidence,day(a.as_of))
    except (ValueError,OSError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
