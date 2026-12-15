# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved antimalware update and scan evidence, without executing scans."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path
def field(x,p):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError("invalid evidence field")
    return x
def word(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}")
def version(x):return tuple(map(int,field(x,r"[0-9]{1,6}(?:\.[0-9]{1,6}){3}").split(".")))
def moment(x):return datetime.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z")[:-1]+"+00:00")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected evidence fields")
def check(b,r,t):
    shape(b,"schema host owner engine_floor signature_floor max_capture_hours max_signature_hours max_scan_hours")
    shape(r,"schema host capture recorded AMEngineVersion AntivirusSignatureVersion AntivirusSignatureLastUpdated QuickScanEndTime")
    if b["schema"]!="nullify.defender.baseline/v1" or r["schema"]!="nullify.defender.snapshot/v1":raise ValueError("unsupported schema")
    host=word(b["host"]);capture=word(r["capture"]);owner=word(b["owner"])
    if word(r["host"])!=host:raise ValueError("wrong host evidence")
    seen=moment(r["recorded"])
    if seen>t:raise ValueError("future capture")
    for k in ("max_capture_hours","max_signature_hours","max_scan_hours"):
        if type(b[k]) is not int or not 1<=b[k]<=8760:raise ValueError("invalid age limit")
    flags=[]
    if t-seen>timedelta(hours=b["max_capture_hours"]):flags.append("capture_stale")
    for observed,rk,label in (("AMEngineVersion","engine_floor","engine"),("AntivirusSignatureVersion","signature_floor","signature")):
        expected=version(b[rk]);v=r[observed]
        if v is None:flags.append(label+"_version_missing")
        elif version(v)<expected:flags.append(label+"_version_below_floor")
    for observed,rk,label in (("AntivirusSignatureLastUpdated","max_signature_hours","signature_update"),("QuickScanEndTime","max_scan_hours","quick_scan")):
        v=r[observed]
        if v is None:flags.append(label+"_missing")
        else:
            timestamp=moment(v)
            if timestamp>seen:raise ValueError("event after capture")
            if t-timestamp>timedelta(hours=b[rk]):flags.append(label+"_stale")
    return dict(host=host,capture=capture,owner=owner,findings=flags,ready=not flags)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(1048577)
    if len(b)>1048576:raise ValueError("oversize input")
    return b
def parse(d):return json.loads(d,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("policy",type=Path);p.add_argument("snapshot",type=Path)
    p.add_argument("--sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.policy)
        if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),field(a.sha256,r"[0-9a-f]{64}")):raise ValueError("baseline pin mismatch")
        b=parse(raw);r=parse(read(a.snapshot));now=moment(a.as_of);out=check(b,r,now);report=dict(initial=out,ready=out["ready"])
        if a.recheck:
            fresh=parse(read(a.recheck));later=check(b,fresh,now)
            if moment(fresh["recorded"])<=moment(r["recorded"]) or fresh["capture"]==r["capture"]:raise ValueError("not a newer capture")
            report.update(recheck=later,ready=later["ready"],resolved=sorted(set(out["findings"])-set(later["findings"])) if "capture_stale" not in later["findings"] else [])
    except (ValueError,OSError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(report,sort_keys=True));return int(not report["ready"])
if __name__=="__main__":sys.exit(main())
