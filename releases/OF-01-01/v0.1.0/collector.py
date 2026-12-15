# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Normalize saved firmware evidence exports; never read live hardware."""
import argparse,hashlib,json,re,sys
from datetime import date
from pathlib import Path
GUID="8be4df61-93ca-11d2-aa0d-00e098032b8c"
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
def capped(path,n=1048576):
    with path.open("rb") as f:b=f.read(n+1)
    if len(b)>n:raise ValueError("oversize")
    return b
def boot(root):
    a,b=[capped(root/(k+"-"+GUID),5) for k in ("SecureBoot","SetupMode")]
    if any(len(v)!=5 or v[-1] not in (0,1) for v in (a,b)):raise ValueError("malformed flags")
    return digest(dict(secure_boot=a[-1],setup_mode=b[-1]))
def pcr(data):
    lines=data.decode().strip().splitlines()
    if not lines or lines.pop(0).strip()!="sha256:":raise ValueError("missing bank")
    out={}
    for line in lines:
        m=re.fullmatch(r"\s*(0|2|4|7)\s*:\s*0x([a-fA-F0-9]{64})\s*",line)
        if not m or m[1] in out:raise ValueError("malformed or duplicate PCR")
        out[m[1]]=m[2].lower()
    if set(out)!={"0","2","4","7"}:raise ValueError("missing PCR")
    return digest(out)
def inventory(data):
    def pairs(p):
        d=dict(p)
        if len(p)!=len(d):raise ValueError("duplicate JSON key")
        return d
    d=json.loads(data,object_pairs_hook=pairs); out={}
    if not isinstance(d,dict) or not isinstance(d.get("Devices"),list):raise ValueError("invalid inventory")
    for r in d["Devices"]:
        if not isinstance(r,dict):raise ValueError("invalid inventory record")
        ident,v=r.get("DeviceId"),r.get("Version")
        if not isinstance(ident,str) or not ident or not isinstance(v,str) or not v or ident in out:raise ValueError("invalid inventory record")
        out[ident]=v
    if not out:raise ValueError("empty inventory")
    return digest(out)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--device",required=True);a.add_argument("--source",required=True)
    a.add_argument("--recorded-on",required=True)
    a.add_argument("--exports",type=Path,required=True)
    q=a.parse_args()
    if not all(re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",v) for v in (q.device,q.source)):a.error("invalid opaque identifier")
    try:
        if date.fromisoformat(q.recorded_on).isoformat()!=q.recorded_on:raise ValueError()
    except ValueError:a.error("invalid capture date")
    control={}; status={}
    def take(k,fn,supported=True):
        if not supported:status[k]="unsupported";return
        try:control[k]=dict(sha256=fn(),recorded_on=q.recorded_on,source=q.source);status[k]="collected"
        except OSError:status[k]="unavailable"
        except (ValueError,RecursionError):status[k]="invalid_export"
    root=q.exports
    take("secure_boot",lambda:boot(root))
    take("tpm_pcr",lambda:pcr(capped(root/"pcr.txt")))
    take("firmware_inventory",lambda:inventory(capped(root/"inventory.json")))
    take("firmware_image",lambda:hashlib.sha256(capped(root/"firmware.bin",64*1024*1024)).hexdigest())
    print(json.dumps(status,sort_keys=True),file=sys.stderr)
    print(json.dumps(dict(schema="nullify.firmware.observation/v1",device=q.device,observed_on=q.recorded_on,controls=control),sort_keys=True))
    return int(len(control)!=len(status))
if __name__=="__main__":sys.exit(main())
