# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Join declared patch findings to an offline CISA KEV export and make a work queue."""
import argparse
import csv
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}",re.ASCII)
CVE=re.compile(r"CVE-[0-9]{4}-[0-9]{4,12}",re.ASCII)
DATE=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",re.ASCII)
CRIT={"critical":0,"high":1,"normal":2}
EXPOSURE={"internet":0,"internal":1,"unknown":2}
MAX_BYTES=32*1024*1024
MAX_ROWS=50000

def need(ok,msg):
    if not ok:
        raise ValueError(msg)

def pairs(items):
    obj={}
    for k,v in items:
        need(k not in obj,"duplicate JSON key")
        obj[k]=v
    return obj

def load(path):
    p=Path(path)
    need(stat.S_ISREG(p.lstat().st_mode),"expected regular export file")
    fd=os.open(p,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_NONBLOCK",0)|getattr(os,"O_BINARY",0))
    with os.fdopen(fd,"rb") as f:
        need(stat.S_ISREG(os.fstat(f.fileno()).st_mode),"expected regular export file")
        raw=f.read(MAX_BYTES+1)
    return parsed(raw)

def parsed(raw):
    need(len(raw)<=MAX_BYTES,"input exceeds 32 MiB")
    return json.loads(raw,object_pairs_hook=pairs),hashlib.sha256(raw).hexdigest()

def ident(x):
    need(type(x) is str and ID.fullmatch(x),"invalid opaque identifier")
    return x

def cve(x):
    need(type(x) is str and CVE.fullmatch(x),"invalid CVE identifier")
    return x

def day(x):
    need(type(x) is str and DATE.fullmatch(x),"expected ISO calendar date")
    return date.fromisoformat(x)

def arr(x):
    need(type(x) is list and len(x)<=MAX_ROWS,"expected no more than 50000 rows")
    return x

def fields(d,keys):
    need(type(d) is dict and set(d)==set(keys.split()),"unexpected input fields")

def index_kev(kev,asof):
    need(type(kev) is dict,"KEV catalogue must be an object")
    needed={"catalogVersion","dateReleased","count","vulnerabilities"}
    need(needed<=kev.keys(),"expected CISA KEV catalogue fields")
    need(type(kev["dateReleased"]) is str and "T" in kev["dateReleased"],"unrecognized KEV release timestamp")
    released=day(kev["dateReleased"].split("T",1)[0])
    feed=arr(kev["vulnerabilities"])
    need(type(kev["count"]) is int and kev["count"]==len(feed),"KEV count does not match export")
    ident(kev["catalogVersion"])
    result={}
    for row in feed:
        need(type(row) is dict and {"cveID","dateAdded","dueDate"}<=row.keys(),"invalid KEV row")
        k=cve(row["cveID"]); added=day(row["dateAdded"]); due=day(row["dueDate"])
        need(k not in result and added<=due and added<=released,"duplicate or chronologically inconsistent KEV row")
        result[k]=(added,due)
    need(released<=asof,"KEV snapshot postdates requested cutoff")
    return result,released

def queue(kev,inventory,as_of):
    now=day(as_of)
    source,released=index_kev(kev,now)
    fields(inventory,"findings")
    output=[]
    seen=set(); pairs_seen=set()
    counts={"open":0,"remediated":0,"open_kev":0,"local_overdue":0,"missing_owner":0,"missing_local_target":0}
    for item in arr(inventory["findings"]):
        fields(item,"id asset cve owner criticality exposure state local_target evidence_ref")
        key,asset,k=ident(item["id"]),ident(item["asset"]),cve(item["cve"])
        need(key not in seen and (asset,k) not in pairs_seen,"duplicate finding ID or asset/CVE pair")
        seen.add(key);pairs_seen.add((asset,k))
        owner=item["owner"]; target=item["local_target"]; evidence=item["evidence_ref"]
        if owner is not None:
            owner=ident(owner)
        if target is not None:
            target=day(target)
        if evidence is not None:
            evidence=ident(evidence)
        crit=item["criticality"]; exposure=item["exposure"]; state=item["state"]
        need(type(crit) is str and type(exposure) is str and crit in CRIT and exposure in EXPOSURE and state in ("open","remediated"),
             "unrecognized criticality, exposure or state")
        if state=="remediated":
            need(evidence is not None,"remediated finding requires an evidence reference")
            counts["remediated"]+=1
            continue
        known=k in source
        overdue=target is not None and now>target
        counts["open"]+=1; counts["open_kev"]+=known; counts["local_overdue"]+=overdue
        counts["missing_owner"]+=owner is None; counts["missing_local_target"]+=target is None
        output.append({"id":key,"asset":asset,"cve":k,"owner":owner,"criticality":crit,"exposure":exposure,
                       "kev_listed":known,"kev_display_due":source[k][1].isoformat() if known else None,
                       "local_target":target.isoformat() if target else None,"local_overdue":overdue})
    output.sort(key=lambda r:(not r["kev_listed"],not r["local_overdue"],CRIT[r["criticality"]],EXPOSURE[r["exposure"]],
                              r["local_target"] or "9999-12-31",r["asset"],r["cve"]))
    return {"schema":"nullify.patchqueue.v1","as_of":as_of,"kev_released_on":released.isoformat(),
            "kev_snapshot_age_days":(now-released).days,"summary":counts,"queue":output}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("kev",nargs="?");p.add_argument("inventory",nargs="?")
    p.add_argument("--as-of",required=True)
    p.add_argument("--stdin",action="store_true")
    p.add_argument("--format",choices=("json","csv"),default="json")
    p.add_argument("--require-owned",action="store_true")
    a=p.parse_args(argv)
    try:
        if a.stdin:
            need(a.kev is None and a.inventory is None,"stdin mode takes no file arguments")
            d,hash=parsed(sys.stdin.buffer.read(MAX_BYTES+1));fields(d,"kev inventory")
            report=queue(d["kev"],d["inventory"],a.as_of);report["input_sha256"]={"stdin":hash}
        else:
            need(a.kev is not None and a.inventory is not None,"provide KEV and inventory files or use --stdin")
            kev,k=load(a.kev);inv,i=load(a.inventory)
            report=queue(kev,inv,a.as_of);report["input_sha256"]={"kev":k,"inventory":i}
        if a.format=="json":
            print(json.dumps(report,indent=2,sort_keys=True))
        else:
            fields_csv="id asset cve owner criticality exposure kev_listed kev_display_due local_target local_overdue".split()
            w=csv.DictWriter(sys.stdout,fieldnames=fields_csv,lineterminator="\n")
            w.writeheader();w.writerows(report["queue"])
    except (OSError,ValueError,TypeError,OverflowError,RecursionError) as e:
        p.exit(2,f"{e}\n")
    return 3 if a.require_owned and report["summary"]["missing_owner"] else 0

if __name__=="__main__":
    raise SystemExit(main())
