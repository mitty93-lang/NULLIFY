# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare saved payment-page script inventories without loading scripts."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path

def syntax(x,pattern,message):
    if not isinstance(x,str) or not re.fullmatch(pattern,x):raise ValueError(message)
    return x

def token(x):return syntax(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque identifier")
def digest(x):return syntax(x,r"[0-9a-f]{64}","expected lowercase SHA-256")
def day(x):return date.fromisoformat(syntax(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))

def shape(x,names):
    if not isinstance(x,dict) or set(x)!=set(names.split()):raise ValueError("unexpected record fields")

def index(array,fields):
    if not isinstance(array,list) or len(array)>20000:raise ValueError("expected an array of at most 20000 records")
    result={}
    for row in array:
        shape(row,fields)
        key=(token(row["page"]),token(row["slot"]))
        if key in result:raise ValueError("duplicate page and slot")
        result[key]=row
    return result

def audit(x):
    shape(x,"as_of baseline observed approvals")
    now=day(x["as_of"])
    base=index(x["baseline"],"page slot digest"); observed=index(x["observed"],"page slot digest")
    approvals=index(x["approvals"],"page slot previous new approval_id expires_on")
    if not base:raise ValueError("no approved baseline")
    for d in (base,observed):
        for r in d.values():digest(r["digest"])
    for key,r in approvals.items():
        token(r["approval_id"]);day(r["expires_on"])
        if key not in base or digest(r["previous"])!=base[key]["digest"] or r["previous"]==digest(r["new"]):
            raise ValueError("approval is not tied to a distinct transition from baseline")
    outcomes=[]; counts={}
    for key in sorted(base.keys() | observed.keys()):
        before=base.get(key,{}).get("digest"); after=observed.get(key,{}).get("digest"); approved=approvals.get(key)
        row=dict(page=key[0],slot=key[1],prior=before,observed=after)
        if before is None: status="unexpected"
        elif after is None: status="missing"
        elif before==after: status="match"
        elif approved and approved["new"]==after:
            status="approved_change" if day(approved["expires_on"])>now else "expired_approval"
            row["approval_id"]=approved["approval_id"]
        else: status="unapproved_change"
        row["status"]=status
        counts[status]=counts.get(status,0)+1
        outcomes.append(row)
    return {"counts":counts,"results":outcomes,"review_needed":any(r["status"] not in ("match","approved_change") for r in outcomes)}

def pairs(items):
    d=dict(items)
    if len(d)!=len(items):raise ValueError("duplicate JSON key")
    return d

def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as stream: data=stream.read(8*1024*1024+1)
        if len(data)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        result=audit(json.loads(data.decode("utf-8"),object_pairs_hook=pairs))
    except (OSError,ValueError,RecursionError) as error:
        print("Input rejected: "+str(error),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(result["review_needed"])

if __name__=="__main__":sys.exit(main())
