# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Choose a recoverable backup chain from offline catalogue exports."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_BYTES = 16 * 1024 * 1024
MAX_RECORDS = 50000
MAX_CHAIN = 10000
STAMP = "%Y-%m-%dT%H:%M:%SZ"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", re.ASCII)

def unique(pairs):
    result = {}
    for k,v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result

def read(path):
    p=Path(path)
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError("expected regular input file")
    fd=os.open(p,os.O_RDONLY | getattr(os,"O_NOFOLLOW",0) | getattr(os,"O_NONBLOCK",0)
               | getattr(os,"O_BINARY",0))
    with os.fdopen(fd,"rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("expected regular input file")
        raw=stream.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("input exceeds 16 MiB")
    return json.loads(raw,object_pairs_hook=unique),hashlib.sha256(raw).hexdigest()

def require_fields(record, fields):
    if type(record) is not dict or set(record)!=set(fields.split()):
        raise ValueError("unexpected record fields")

def ident(value):
    if type(value) is not str or not ID.fullmatch(value):
        raise ValueError("invalid identifier")
    return value

def stamp(value):
    dt=datetime.strptime(value,STAMP)
    if dt.strftime(STAMP)!=value:
        raise ValueError("timestamp must use whole-second UTC")
    return dt

def array(value):
    if type(value) is not list or len(value)>MAX_RECORDS:
        raise ValueError("expected no more than 50000 rows")
    return value

def plan(catalogue,policy,as_of):
    require_fields(catalogue,"backups")
    require_fields(policy,"workloads")
    cutoff=stamp(as_of)
    targets={}
    for row in array(policy["workloads"]):
        require_fields(row,"workload max_age_seconds")
        w=ident(row["workload"])
        age=row["max_age_seconds"]
        if w in targets or type(age) is not int or not 0<=age<=315360000:
            raise ValueError("duplicate workload or invalid max_age_seconds")
        targets[w]=age
    if not targets:
        raise ValueError("at least one workload is required")
    byid={}
    for row in array(catalogue["backups"]):
        require_fields(row,"id workload kind parent recovery_point status")
        key,w=ident(row["id"]),ident(row["workload"])
        if key in byid:
            raise ValueError("duplicate backup ID")
        kind,st=row["kind"],row["status"]
        if kind not in ("full","incremental","differential") or st not in ("available","missing","quarantined"):
            raise ValueError("unrecognized backup kind or status")
        parent=row["parent"]
        if kind=="full" and parent is not None:
            raise ValueError("full backup must not declare a parent")
        if kind!="full":
            parent=ident(parent)
        byid[key]=(w,kind,parent,stamp(row["recovery_point"]),st,row["recovery_point"])
    health={}
    candidates={w:[] for w in targets}
    ignored=0
    for key, (w,kind,parent,when,st,_ts) in sorted(byid.items(),key=lambda x:(x[1][3],x[0])):
        if w not in targets:
            ignored+=1
            continue
        if when>cutoff:
            continue
        reason,fault,length=None,None,1
        if st!="available":
            reason,fault="backup_"+st,key
        elif parent is not None:
            ancestor=byid.get(parent)
            if ancestor is None:
                reason,fault="parent_not_in_export",parent
            elif ancestor[0]!=w:
                reason,fault="parent_workload_mismatch",parent
            elif ancestor[3]>=when:
                reason,fault="parent_not_earlier",parent
            elif kind=="differential" and ancestor[1]!="full":
                reason,fault="differential_parent_not_full",parent
            else:
                pr,pf,depth=health[parent]
                if pr is not None:
                    reason,fault=pr,pf
                elif depth>=MAX_CHAIN:
                    reason,fault="chain_too_long",key
                else:
                    length=depth+1
        health[key]=(reason,fault,length)
        candidates[w].append((when,key,length,reason,fault))

    totals={"workloads":len(targets),"within_goal":0,"older_than_goal":0,"unrecoverable":0}
    rows=[]
    for w,age in sorted(targets.items()):
        records=candidates[w]
        best=None
        for when,key,length,reason,fault in records:
            if reason is None and (best is None or when>best[0] or
                                   (when==best[0] and (length,key)<(best[2],best[1]))):
                best=(when,key,length)
        item={"workload":w,"max_age_seconds":age,"eligible_catalogue_rows":len(records),
              "selected":None,"restore_steps":[]}
        if best is None:
            st="unrecoverable"
        else:
            t,key,_=best
            seconds=int((cutoff-t).total_seconds())
            st="within_goal" if seconds<=age else "older_than_goal"
            item.update(selected=key,recovery_point=byid[key][5],age_seconds=seconds)
            chain=[]
            while key is not None:
                row=byid[key]
                chain.append({"backup":key,"kind":row[1],"recovery_point":row[5]})
                key=row[2]
            item["restore_steps"]=chain[::-1]
        item["status"]=st
        totals[st]+=1
        item["blocked_candidates"]=[{"backup":key,"reason":reason,"first_failed_dependency":fault} for when,key,length,reason,fault in
                                    sorted(records,key=lambda r:(r[0],r[1]),reverse=True)
                                    if reason is not None and (best is None or when>=best[0])]
        rows.append(item)
    return {"schema_version":1,"as_of":as_of,"counts":totals,
            "ignored_nonpolicy_rows":ignored,"workloads":rows}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalogue")
    p.add_argument("policy")
    p.add_argument("--as-of",required=True)
    p.add_argument("--require-goals",action="store_true")
    a=p.parse_args(argv)
    try:
        cat,c=read(a.catalogue); pol,d=read(a.policy)
        report=plan(cat,pol,a.as_of)
        report["input_sha256"]={"catalogue":c,"policy":d}
        print(json.dumps(report,sort_keys=True,indent=2))
    except (OSError,ValueError,TypeError,RecursionError) as exc:
        p.exit(2,f"{exc}\n")
    return 3 if a.require_goals and report["counts"]["within_goal"]!=report["counts"]["workloads"] else 0

if __name__=="__main__":
    raise SystemExit(main())
