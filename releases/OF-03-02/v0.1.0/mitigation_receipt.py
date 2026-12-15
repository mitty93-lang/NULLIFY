# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved defensive incident milestone timing and owner receipts."""
import argparse,json,re,sys
from datetime import datetime,timedelta
from pathlib import Path
def field(x,p,m):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError(m)
    return x
def time(x):return datetime.fromisoformat(field(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z","expected UTC minute timestamp")[:-1]+"+00:00")
def word(x):return field(x,r"[A-Za-z0-9_.:-]{1,80}","invalid opaque ID")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def indexed(x,key,n):
    if not isinstance(x,list) or len(x)>25000:raise ValueError("expected bounded array")
    obj={}
    for row in x:
        shape(row,n);k=word(row[key])
        if k in obj:raise ValueError("duplicate identifier")
        obj[k]=row
    return obj
def audit(d):
    shape(d,"as_of services cases");now=time(d["as_of"])
    services=indexed(d["services"],"service","service team ack_minutes mitigated_minutes")
    cases=indexed(d["cases"],"case","case service opened acknowledged mitigated team receipt")
    if not services or not cases:raise ValueError("require a policy and observed case")
    for s in services.values():
        word(s["team"]);a,b=s["ack_minutes"],s["mitigated_minutes"]
        if type(a) is not int or type(b) is not int or not 0<=a<=b<=10080:raise ValueError("invalid milestone thresholds")
    output=[]
    for k,r in sorted(cases.items()):
        sid=word(r["service"])
        if sid not in services:raise ValueError("unknown service")
        s=services[sid];opened=time(r["opened"]);word(r["receipt"])
        actual_team=None if r["team"] is None else word(r["team"])
        ack=None if r["acknowledged"] is None else time(r["acknowledged"])
        mit=None if r["mitigated"] is None else time(r["mitigated"])
        if opened>now or (ack is not None and not opened<=ack<=now) or (mit is not None and (ack is None or not ack<=mit<=now)):
            raise ValueError("invalid milestone chronology")
        findings=[];statuses={}
        for name,observed,limit in (("acknowledgment",ack,s["ack_minutes"]),("mitigation",mit,s["mitigated_minutes"])):
            delta=(observed or now)-opened
            if delta>timedelta(minutes=limit):
                findings.append(name+("_late" if observed is not None else "_overdue"))
                statuses[name]="late" if observed is not None else "overdue"
            else:statuses[name]="recorded" if observed is not None else "pending"
        if ack is not None and actual_team!=s["team"]:findings.append("incorrect_or_missing_team")
        output.append(dict(case=k,service=sid,expected_team=s["team"],status=statuses,receipt=r["receipt"],findings=findings))
    return dict(as_of=d["as_of"],cases=output,review_needed=any(r["findings"] for r in output))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("snapshot",type=Path)
    try:
        with p.parse_args().snapshot.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:raise ValueError("snapshot exceeds 8 MiB")
        out=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (OSError,ValueError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(out["review_needed"])
if __name__=="__main__":sys.exit(main())
