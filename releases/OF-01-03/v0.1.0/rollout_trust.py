# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Verify signed firmware rollout approvals against a saved staging inventory."""
import argparse,hashlib,hmac,json,re,subprocess,sys,tempfile
from datetime import date
from pathlib import Path
def text(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def pin(x):return text(x,r"[0-9a-f]{64}","invalid SHA-256")
def ident(x):return text(x,r"[A-Za-z0-9+_.:-]{1,80}","invalid opaque ID")
def day(x):return date.fromisoformat(text(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","invalid date"))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p,limit):
    with p.open("rb") as f:b=f.read(limit+1)
    if len(b)>limit:raise ValueError("file exceeds data limit")
    return b
def signed(manifest,signature,key,expected):
    if not hmac.compare_digest(hashlib.sha256(key).hexdigest(),pin(expected)):raise ValueError("public key pin mismatch")
    if b"-----BEGIN PUBLIC KEY-----" not in key:raise ValueError("expected public-key PEM")
    if not signature:raise ValueError("unsigned manifest")
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        for n,b in (("manifest",manifest),("signature",signature),("public.pem",key)):(p/n).write_bytes(b)
        pcheck=subprocess.run(["openssl","dgst","-sha256","-verify",str(p/"public.pem"),"-signature",str(p/"signature"),str(p/"manifest")],capture_output=True,timeout=10)
        if pcheck.returncode:raise ValueError("manifest signature invalid")
def index(rows,fields):
    if not isinstance(rows,list) or len(rows)>20000:raise ValueError("invalid inventory size")
    d={}
    for r in rows:
        shape(r,fields);k=ident(r["component"]);ident(r["version"]);pin(r["sha256"])
        if k in d:raise ValueError("duplicate component")
        d[k]=r
    return d
def audit(m,s,now):
    shape(m,"schema campaign fleet issued expires max_age_days approved")
    shape(s,"schema campaign fleet captured staged")
    if m["schema"]!="nullify.rollout.approvals/v1" or s["schema"]!="nullify.rollout.inventory/v1":raise ValueError("unsupported schema")
    if (ident(m["fleet"]),ident(m["campaign"]))!=(ident(s["fleet"]),ident(s["campaign"])):raise ValueError("wrong rollout scope")
    issued,expires,captured=day(m["issued"]),day(m["expires"]),day(s["captured"])
    age=m["max_age_days"]
    if not issued<expires or captured>now or type(age) is not int or not 0<=age<=365:raise ValueError("invalid dates or maximum age")
    a=index(m["approved"],"component version sha256 owner")
    v=index(s["staged"],"component version sha256")
    if not a:raise ValueError("no approved components")
    for r in a.values():ident(r["owner"])
    out=[]
    for k in sorted(a.keys()|v.keys()):
        expected=a.get(k); current=v.get(k); findings=[]
        if not issued<=now<expires:findings.append("approval_outside_window")
        if captured<issued or (now-captured).days>age:findings.append("stale_snapshot")
        if expected is None:findings.append("unexpected")
        elif current is None:findings.append("missing")
        else:
            if expected["version"]!=current["version"]:findings.append("wrong_version")
            if not hmac.compare_digest(expected["sha256"],current["sha256"]):findings.append("digest_mismatch")
        out.append(dict(component=k,owner=expected["owner"] if expected else None,findings=findings))
    return dict(fleet=m["fleet"],campaign=m["campaign"],captured=s["captured"],verified_manifest=True,controls=out,ready=not any(r["findings"] for r in out))
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("manifest","signature","public_key","inventory"):p.add_argument(k,type=Path)
    p.add_argument("--public-key-sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path)
    a=p.parse_args()
    try:
        raw=read(a.manifest,4194304);signed(raw,read(a.signature,16384),read(a.public_key,16384),a.public_key_sha256)
        m=json.loads(raw,object_pairs_hook=pairs);s=json.loads(read(a.inventory,4194304),object_pairs_hook=pairs);n=day(a.as_of)
        start=audit(m,s,n);out=dict(initial=start,ready=start["ready"])
        if a.recheck:
            later=json.loads(read(a.recheck,4194304),object_pairs_hook=pairs)
            if not isinstance(later,dict) or day(later.get("captured"))<=day(s["captured"]):raise ValueError("recheck must be newer")
            result=audit(m,later,n);out.update(recheck=result,ready=result["ready"])
    except (ValueError,OSError,RecursionError,subprocess.SubprocessError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
