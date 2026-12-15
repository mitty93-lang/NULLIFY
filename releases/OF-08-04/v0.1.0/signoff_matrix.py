# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Check saved CI evidence and approvals against an exact release digest."""
import argparse,json,re,sys
from datetime import date
from pathlib import Path

def form(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def day(x):return date.fromisoformat(form(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}","expected YYYY-MM-DD"))
def token(x):return form(x,r"[a-zA-Z0-9_.:-]{1,80}","invalid identifier")
def pin(x):return form(x,r"[a-f0-9]{64}","expected lowercase SHA-256")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(rows,keys):
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError("expected bounded record array")
    objects={}
    for x in rows:
        shape(x,keys); k=token(x["gate"])
        if k in objects:raise ValueError("duplicate gate")
        objects[k]=x
    return objects

def audit(x):
    shape(x,"as_of artifact requirements receipts waivers")
    now=day(x["as_of"]); artifact=pin(x["artifact"])
    rules=index(x["requirements"],"gate owner max_age_days waivable")
    receipts=index(x["receipts"],"gate artifact date outcome receipt")
    waivers=index(x["waivers"],"gate artifact dates_from expires approver receipt")
    if not rules:raise ValueError("no required release gate")
    for r in rules.values():
        token(r["owner"])
        if type(r["waivable"]) is not bool or type(r["max_age_days"]) is not int or not 0<=r["max_age_days"]<=365:
            raise ValueError("invalid requirement tolerance")
    for k,r in receipts.items():
        pin(r["artifact"]);token(r["receipt"])
        if k not in rules or day(r["date"])>now or r["outcome"] not in ("pass","fail"):
            raise ValueError("unknown, invalid or future CI receipt")
    for k,w in waivers.items():
        pin(w["artifact"]);token(w["receipt"]);token(w["approver"])
        if k not in rules or day(w["dates_from"])>=day(w["expires"]):raise ValueError("invalid waiver authority window")
    results=[]
    for k,rule in sorted(rules.items()):
        r=receipts.get(k);w=waivers.get(k); row={"gate":k,"owner":rule["owner"]}
        if r:row["receipt"]=r["receipt"]
        if r is None:status="missing"
        elif r["artifact"]!=artifact:status="wrong_artifact"
        elif (now-day(r["date"])).days>rule["max_age_days"]:status="stale"
        elif r["outcome"]=="pass":status="pass"
        elif not w:status="failed"
        elif not rule["waivable"]:status="waiver_disallowed"
        elif w["artifact"]!=artifact:status="waiver_wrong_artifact"
        elif w["approver"]==rule["owner"]:status="waiver_not_independent"
        elif not day(r["date"])<=day(w["dates_from"])<=now<day(w["expires"]):status="waiver_not_effective"
        else:status="waived"; row["waiver"]=w["receipt"]
        row["status"]=status;results.append(row)
    return {"artifact":artifact,"gates":results,"ready":all(x["status"] in ("pass","waived") for x in results)}

def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d

def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as file:raw=file.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (OSError,ValueError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(not r["ready"])
if __name__=="__main__":sys.exit(main())
