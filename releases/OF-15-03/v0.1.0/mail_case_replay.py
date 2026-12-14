# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved mailbox-compromise response timeline evidence."""
import argparse,hashlib,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
PHASES=("identified","contained","reviewed","restore_verified")
def exact(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):raise ValueError("invalid fields")
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque reference")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def assess(x):
    exact(x,"case mailboxes events")
    case=label(x["case"])
    if not isinstance(x["mailboxes"],list) or not 1<=len(x["mailboxes"])<=5000:raise ValueError("invalid mailbox list")
    mb=list(map(label,x["mailboxes"]))
    if len(set(mb))!=len(mb):raise ValueError("duplicate mailbox")
    steps={k:{} for k in mb}
    if not isinstance(x["events"],list) or len(x["events"])>20000:raise ValueError("invalid event list")
    for r in x["events"]:
        exact(r,"mailbox phase second receipt")
        k,p,t=label(r["mailbox"]),label(r["phase"]),r["second"];label(r["receipt"])
        if k not in steps or p not in PHASES or p in steps[k] or type(t) is not int or not 0<=t<=4102444800:
            raise ValueError("invalid or repeated response event")
        steps[k][p]=r
    out=[]
    for k,got in sorted(steps.items()):
        now=-1;blocked=False;rows=[]
        for p in PHASES:
            r=got.get(p)
            if not r:status="missing"
            elif blocked:status="prerequisite_unmet"
            elif r["second"]<=now:status="out_of_order"
            else:status="verified";now=r["second"]
            blocked=blocked or status!="verified"
            rows.append(dict(phase=p,status=status,second=r["second"] if r else None,receipt=r["receipt"] if r else None))
        out.append(dict(mailbox=k,ready=not blocked,timeline=rows))
    return dict(schema="mail-case-replay/v1",case=case,mailboxes=out,unresolved=sum(not r["ready"] for r in out))
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT);p.add_argument("case",type=Path)
    print("Created by "+CREDIT,file=sys.stderr)
    try:
        with p.parse_args().case.open("rb") as f:b=f.read(4194305)
        if len(b)>4194304:raise ValueError("input too large")
        o=assess(json.loads(b.decode(),object_pairs_hook=unique));o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2));return int(bool(o["unresolved"]))
    except (ValueError,OSError,RecursionError) as e:print("MailCaseReplay: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
