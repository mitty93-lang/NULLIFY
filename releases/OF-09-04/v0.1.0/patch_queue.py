# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Track approved offline dependency maintenance obligations and exceptions."""
import argparse,datetime,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"\d{4}-\d\d-\d\d",x):raise ValueError("invalid date")
    return datetime.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def index(xs,k,item):
    if not isinstance(xs,list) or len(xs)>20000:raise ValueError("invalid record list")
    out={}
    for r in xs:
        fields(r,k);key=ident(r[item])
        if key in out:raise ValueError("duplicate record")
        out[key]=r
    return out
def queue(x):
    fields(x,"as_of obligations inventory exceptions");at=day(x["as_of"])
    obligations=index(x["obligations"],"ticket component required due owner","ticket")
    inventory=index(x["inventory"],"component installed","component")
    exceptions=index(x["exceptions"],"ticket observed expires approver receipt","ticket")
    if not obligations or exceptions.keys()-obligations.keys():raise ValueError("empty or unknown ticket scope")
    for r in inventory.values():ident(r["installed"])
    out=[]
    for k,p in obligations.items():
        component=ident(p["component"]);want=ident(p["required"]);due=day(p["due"]);owner=ident(p["owner"])
        r,e=inventory.get(component),exceptions.get(k)
        exception=False
        if e:
            ident(e["receipt"]);old=ident(e["observed"]);approver=ident(e["approver"])
            expires=day(e["expires"])
            exception=r is not None and old==r["installed"] and approver.casefold()!=owner.casefold() and expires>=at
        if r is None:state="inventory_missing"
        elif r["installed"]==want:state="done"
        elif exception:state="excepted"
        else:state="overdue" if due<at else "pending"
        out.append(dict(ticket=k,owner=owner,component=component,state=state,due=due.isoformat()))
    out.sort(key=lambda q:(q["due"],q["owner"],q["ticket"]))
    return {"schema":"patch-queue/v1","obligations":out,"held":sum(r["state"] not in ("done","excepted") for r in out)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("review",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().review.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=queue(json.loads(b.decode(),object_pairs_hook=unique));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (ValueError,OSError,RecursionError) as e:print("PatchQueue: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
