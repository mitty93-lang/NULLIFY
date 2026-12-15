# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved endpoint control checks and approved temporary exceptions."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path

def token(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",s):
        raise ValueError("invalid opaque identifier")
    return s

def day(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",s):
        raise ValueError("date must be YYYY-MM-DD")
    return date.fromisoformat(s)

def shape(x,names):
    if not isinstance(x,dict) or set(x)!=set(names.split()):
        raise ValueError("unexpected or missing fields")

def rows(items):
    if not isinstance(items,list) or len(items)>25000:
        raise ValueError("expected at most 25000 rows")
    return items

def checked(data):
    shape(data,"as_of groups assets evidence exceptions")
    now=day(data["as_of"])
    groups=data["groups"]
    if not isinstance(groups,dict) or not groups or len(groups)>1000:
        raise ValueError("provide 1–1000 endpoint groups")
    for group,controls in groups.items():
        token(group)
        if not isinstance(controls,dict) or not controls or len(controls)>100:
            raise ValueError("provide 1–100 controls per group")
        for control,age in controls.items():
            token(control)
            if type(age) is not int or not 0<=age<=3650:raise ValueError("invalid check age")
    fleet={}
    for x in rows(data["assets"]):
        shape(x,"asset group")
        asset=token(x["asset"]); group=token(x["group"])
        if asset in fleet or group not in groups:raise ValueError("duplicate asset or unknown group")
        fleet[asset]=group
    if not fleet or sum(len(groups[g]) for g in fleet.values())>250000:
        raise ValueError("provide assets with at most 250000 assigned checks")
    def index(name,fields):
        result={}
        for x in rows(data[name]):
            shape(x,fields)
            asset=token(x["asset"]); control=token(x["control"])
            key=(asset,control)
            if asset not in fleet or control not in groups[fleet[asset]] or key in result:
                raise ValueError("unknown or duplicate asset/control")
            result[key]=x
        return result
    evidence=index("evidence","asset control checked_on status evidence_id")
    exceptions=index("exceptions","asset control approval_id expires_on")
    for e in evidence.values():
        token(e["evidence_id"])
        if day(e["checked_on"])>now or e["status"] not in ("pass","fail"):
            raise ValueError("future or invalid control evidence")
    for e in exceptions.values():
        token(e["approval_id"]); day(e["expires_on"])
    counts=dict(pass_count=0,excepted_count=0,action_count=0)
    outcomes=[]
    for asset,group in sorted(fleet.items()):
        for control,age in sorted(groups[group].items()):
            e=evidence.get((asset,control)); ex=exceptions.get((asset,control))
            active=ex is not None and day(ex["expires_on"])>now
            row=dict(asset=asset,control=control)
            if e: row["evidence_id"]=e["evidence_id"]
            if not e: result="missing"
            elif (now-day(e["checked_on"])).days>age:result="stale"
            elif e["status"]=="pass":result="pass"
            elif active:
                result="excepted"; row["approval_id"]=ex["approval_id"]; row["expires_on"]=ex["expires_on"]
            else: result="expired_exception" if ex else "failed"
            row["status"]=result
            counts[{"pass":"pass_count","excepted":"excepted_count"}.get(result,"action_count")]+=1
            outcomes.append(row)
    return {"as_of":data["as_of"],"counts":counts,"results":outcomes}

def pairs(values):
    obj=dict(values)
    if len(obj)!=len(values):raise ValueError("duplicate JSON key")
    return obj

def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot",type=Path)
    opt=p.parse_args()
    try:
        with opt.snapshot.open("rb") as f: raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=checked(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr)
        return 2
    print(json.dumps(r,sort_keys=True))
    return int(r["counts"]["action_count"]>0)

if __name__=="__main__":sys.exit(main())
