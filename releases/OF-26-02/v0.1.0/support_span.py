"""Reconcile installed-version support commitments and approved upgrade plans, offline."""
import argparse, datetime as dt, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,90}")
DATE=re.compile(r"\d{4}-\d{2}-\d{2}")
MAX=8*1024*1024
def obj(o,names):
    if not isinstance(o,dict) or set(o)!=set(names.split()):
        raise ValueError("expected keys "+names)
def identifier(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid identifier")
    return x
def day(x):
    if not isinstance(x,str) or not DATE.fullmatch(x):
        raise ValueError("use YYYY-MM-DD")
    return dt.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError("duplicate field")
        d[k]=v
    return d
def rows(x):
    if not isinstance(x,list) or len(x)>25000:
        raise ValueError("invalid row list")
    return x
def reconcile(d):
    obj(d,"as_of lookahead_days minimum_target_days inventory commitments")
    asof=day(d["as_of"])
    ahead,minrun=d["lookahead_days"],d["minimum_target_days"]
    if any(type(x) is not int or not 0<=x<=730 for x in (ahead,minrun)):
        raise ValueError("day thresholds must be integers in 0..730")
    commitments={}
    for r in rows(d["commitments"]):
        obj(r,"component version starts ends source")
        key=(identifier(r["component"]),identifier(r["version"]))
        a,b=day(r["starts"]),day(r["ends"])
        if key in commitments or a>b:
            raise ValueError("duplicate commitment or reversed dates")
        commitments[key]=(a,b,identifier(r["source"]))
    out=[]
    seen=set()
    for i in rows(d["inventory"]):
        obj(i,"asset component installed owner upgrade")
        asset,comp,current,owner=map(identifier,(i["asset"],i["component"],i["installed"],i["owner"]))
        if (asset,comp) in seen:
            raise ValueError("duplicate asset/component")
        seen.add((asset,comp))
        support=commitments.get((comp,current))
        if support is None:
            status="unknown"
        elif asof<support[0]:
            status="not_started"
        elif asof>support[1]:
            status="expired"
        elif (support[1]-asof).days<=ahead:
            status="ending_soon"
        else:
            status="covered"
        issues=[]
        plan=i["upgrade"]
        target=None
        if plan is not None:
            obj(plan,"version change_on approval")
            dest,when,approved=identifier(plan["version"]),day(plan["change_on"]),identifier(plan["approval"])
            new=commitments.get((comp,dest))
            target={"version":dest,"change_on":when.isoformat(),"approval":approved}
            if dest==current:
                issues.append("target_equals_installed")
            if when<asof:
                issues.append("planned_date_passed")
            if support is not None and when>support[1]:
                issues.append("change_after_current_support")
            if new is None:
                issues.append("target_commitment_missing")
            elif not new[0]<=when<=new[1] or (new[1]-when).days<minrun:
                issues.append("target_support_window_insufficient")
        elif status!="covered":
            issues.append("no_approved_upgrade")
        urgency="review" if status in ("expired","not_started","unknown") or issues else "monitor" if status=="ending_soon" else "routine"
        out.append({"asset":asset,"component":comp,"owner":owner,"installed":current,
                    "support_status":status,"support_end":support[1].isoformat() if support else None,
                    "commitment_ref":support[2] if support else None,"upgrade":target,
                    "issues":issues,"disposition":urgency})
    if not out:
        raise ValueError("empty inventory")
    counts=Counter(x["disposition"] for x in out)
    return {"schema":"support-span/v1","as_of":asof.isoformat(),"dispositions":dict(counts),
            "results":sorted(out,key=lambda x:(x["owner"],x["asset"],x["component"]))}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    p.add_argument("inventory",type=Path)
    a=p.parse_args()
    try:
        with a.inventory.open("rb") as f:
            b=f.read(MAX+1)
        if len(b)>MAX:
            raise ValueError("input exceeds 8 MiB")
        o=reconcile(json.loads(b.decode("utf-8"),object_pairs_hook=unique))
        o["input_sha256"]=hashlib.sha256(b).hexdigest()
    except (OSError,ValueError,RecursionError) as e:
        print("SupportSpan: "+str(e),file=sys.stderr)
        return 2
    print(json.dumps(o,sort_keys=True,indent=2))
    return int(o["dispositions"].get("review",0)>0)
if __name__=="__main__":
    sys.exit(main())
