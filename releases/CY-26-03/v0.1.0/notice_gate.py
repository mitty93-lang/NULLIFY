# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Confirm required attribution bytes are present before an OEM package handoff."""
import argparse,hashlib,hmac,json,os,re,stat,sys
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid identifier")
    return x
def filename(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x) or x.endswith("."):raise ValueError("expected safe flat notice filename")
    return x
def sha(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-f0-9]{64}",x):raise ValueError("invalid SHA-256")
    return x
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected record fields")
def index(rows,n):
    if not isinstance(rows,list) or len(rows)>5000:raise ValueError("invalid row population")
    out={}
    for r in rows:
        shape(r,n);k=word(r["component"])
        if k in out:raise ValueError("duplicate component")
        out[k]=r
    return out
def restricted(path,limit):
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("expected regular file")
        b=f.read(limit+1)
    if len(b)>limit:raise ValueError("input exceeds limit")
    return b
def review(p,s,folder):
    shape(p,"schema product channel revision approvals")
    shape(s,"schema product channel revision entries")
    if p["schema"]!="nullify.oem.rights/v1" or s["schema"]!="nullify.oem.contents/v1" or tuple(word(p[k]) for k in ("product","channel","revision"))!=tuple(word(s[k]) for k in ("product","channel","revision")):raise ValueError("wrong release scope")
    expect=index(p["approvals"],"component version license approval notices")
    live=index(s["entries"],"component version license")
    if not expect:raise ValueError("no approved components")
    files={}
    for r in expect.values():
        word(r["version"]);word(r["license"]);word(r["approval"])
        notices=r["notices"]
        if not isinstance(notices,dict) or not 1<=len(notices)<=20:raise ValueError("invalid required notice map")
        for n,h in notices.items():
            filename(n);sha(h)
            if n in files and files[n]!=h:raise ValueError("conflicting required notice bytes")
            files[n]=h
    if len(files)>1000:raise ValueError("too many distinct notice files")
    for r in live.values():word(r["version"]);word(r["license"])
    results=[]
    for k in sorted(expect.keys()|live.keys()):
        a=expect.get(k);b=live.get(k);issues=[]
        if a is None:issues.append("unapproved_component")
        elif b is None:issues.append("missing_expected_component")
        else:
            if a["version"]!=b["version"]:issues.append("wrong_component_version")
            if a["license"]!=b["license"]:issues.append("declared_license_mismatch")
        if issues:results.append(dict(component=k,findings=issues))
    nout=[]
    for n,h in sorted(files.items()):
        try:got=hashlib.sha256(restricted(folder/n,262144)).hexdigest()
        except FileNotFoundError:nout.append(dict(notice=n,finding="missing"))
        else:
            if not hmac.compare_digest(got,h):nout.append(dict(notice=n,finding="bytes_mismatch"))
    return dict(product=p["product"],revision=p["revision"],ready=not results and not nout,components=results,notices=nout)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def parse(x):return json.loads(x,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("approval","export","notices"):p.add_argument(k,type=Path)
    p.add_argument("--sha256",required=True);a=p.parse_args()
    try:
        b=restricted(a.approval,4194304)
        if not hmac.compare_digest(hashlib.sha256(b).hexdigest(),sha(a.sha256)):raise ValueError("plan pin mismatch")
        r=review(parse(b),parse(restricted(a.export,4194304)),a.notices)
    except (OSError,ValueError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(not r["ready"])
if __name__=="__main__":sys.exit(main())
