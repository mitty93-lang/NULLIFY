# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved cloud recovery event metadata with an approved impact scope."""
import argparse,hashlib,hmac,json,re,sys
from datetime import datetime
from pathlib import Path

def name(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque identifier")
    return x
def moment(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z",x):raise ValueError("expected UTC minute")
    return datetime.fromisoformat(x[:-1]+"+00:00")
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected evidence fields")
def rows(x):
    if not isinstance(x,list) or len(x)>10000:raise ValueError("invalid event population")
    return x
def report(p,s,now):
    shape(p,"schema case resources")
    shape(s,"schema case events")
    if p["schema"]!="nullify.cloudcase.scope/v1" or s["schema"]!="nullify.cloudcase.events/v1" or name(p["case"])!=name(s["case"]):raise ValueError("incorrect case scope")
    resources={}
    for r in rows(p["resources"]):
        shape(r,"resource owner max_restore_minutes")
        k=name(r["resource"]);owner=name(r["owner"]);limit=r["max_restore_minutes"]
        if k in resources or type(limit) is not int or not 1<=limit<=43200:raise ValueError("invalid recovery objective")
        resources[k]=(owner,limit)
    if not resources:raise ValueError("no impacted resources approved")
    evidence={k:{} for k in resources};seen=set()
    for r in rows(s["events"]):
        shape(r,"resource stage at receipt")
        k=name(r["resource"]);stage=r["stage"];when=moment(r["at"]);ref=name(r["receipt"])
        if k not in evidence or stage not in ("impact","contained","restored","validated") or ref in seen or stage in evidence[k] or when>now:raise ValueError("duplicate, unknown or future event")
        seen.add(ref);evidence[k][stage]=when
    out=[]
    for k,(owner,limit) in sorted(resources.items()):
        saved=evidence[k];issues=[];previous=None
        for stage in ("impact","contained","restored","validated"):
            current=saved.get(stage)
            if current is None:issues.append("missing_"+stage)
            elif previous is not None and current<previous:issues.append("misordered_"+stage)
            if current is not None:previous=current
        duration=None
        if "impact" in saved:
            end=saved.get("restored",now)
            if end>=saved["impact"]:
                duration=int((end-saved["impact"]).total_seconds()//60)
                if duration>limit:issues.append("restore_objective_exceeded" if "restored" in saved else "restore_objective_overdue")
        out.append(dict(resource=k,owner=owner,min_elapsed=duration,elapsed_kind="restored" if "restored" in saved else "open",findings=issues))
    return dict(case=p["case"],ready=not any(x["findings"] for x in out),resources=out)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("input exceeds limit")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    a=argparse.ArgumentParser(description=__doc__)
    for k in ("scope","events"):a.add_argument(k,type=Path)
    a.add_argument("--scope-sha256",required=True);a.add_argument("--as-of",required=True);q=a.parse_args()
    try:
        raw=read(q.scope)
        if not re.fullmatch(r"[0-9a-f]{64}",q.scope_sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),q.scope_sha256):raise ValueError("independent scope pin mismatch")
        out=report(parse(raw),parse(read(q.events)),moment(q.as_of))
    except (ValueError,OSError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
