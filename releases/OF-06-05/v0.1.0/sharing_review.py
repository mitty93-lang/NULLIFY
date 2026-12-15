# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Check saved collaboration sharing policy against a pinned approval plan."""
import argparse,hashlib,hmac,json,re,sys
from datetime import date
from pathlib import Path
LEVEL={"disabled":0,"members":1,"named_guests":2,"public_link":3}
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def day(x):
    if not isinstance(x,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",x):raise ValueError("invalid date")
    return date.fromisoformat(x)
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def index(rows,n):
    if not isinstance(rows,list) or len(rows)>20000:raise ValueError("invalid record list")
    out={}
    for x in rows:
        shape(x,n); k=word(x["workspace"])
        if k in out:raise ValueError("duplicate workspace")
        out[k]=x
    return out
def lev(v):
    if not isinstance(v,str) or v not in LEVEL:raise ValueError("unsupported mode")
    return LEVEL[v]
def evaluate(p,s,now):
    shape(p,"schema tenant revision maximum_default workspaces exceptions")
    shape(s,"schema tenant revision default_mode captured workspaces")
    if p["schema"]!="nullify.sharing.approval/v1" or s["schema"]!="nullify.sharing.snapshot/v1" or tuple(word(p[k]) for k in ("tenant","revision"))!=tuple(word(s[k]) for k in ("tenant","revision")):raise ValueError("wrong tenant scope")
    cap=lev(p["maximum_default"]);default=lev(s["default_mode"]);captured=day(s["captured"])
    if captured>now:raise ValueError("future snapshot")
    rules=index(p["workspaces"],"workspace owner maximum_mode"); ex=index(p["exceptions"],"workspace approval approver allowed_mode expires")
    obs=index(s["workspaces"],"workspace effective_mode inherited")
    if not rules or not ex.keys()<=rules.keys():raise ValueError("missing policy or unexpected exception")
    for k,r in rules.items():word(r["owner"]);lev(r["maximum_mode"])
    for k,e in ex.items():
        word(e["approval"]);day(e["expires"])
        if word(e["approver"])==rules[k]["owner"] or lev(e["allowed_mode"])<=lev(rules[k]["maximum_mode"]):raise ValueError("invalid exception")
    out=[]
    for k in sorted(rules.keys()|obs.keys()):
        p0=rules.get(k);o=obs.get(k);e=ex.get(k);issues=[];exception=None
        if o is not None:
            actual=lev(o["effective_mode"])
            if type(o["inherited"]) is not bool:raise ValueError("invalid inheritance marker")
            if o["inherited"] and actual!=default:issues.append("inheritance_evidence_conflict")
        if p0 is None:issues.append("workspace_not_approved")
        elif o is None:issues.append("workspace_missing")
        elif actual>lev(p0["maximum_mode"]):
            if e is not None and o["effective_mode"]==e["allowed_mode"]:
                if now>=day(e["expires"]):issues.append("exception_expired")
                else:exception=e["approval"]
            else:issues.append("sharing_exceeds_ceiling")
        out.append(dict(workspace=k,owner=p0["owner"] if p0 else None,findings=issues,approved_exception=exception))
    defaults=[] if default<=cap else ["tenant_default_exceeds_ceiling"]
    return dict(tenant=p["tenant"],captured=s["captured"],default_findings=defaults,results=out,ready=not defaults and not any(r["findings"] for r in out))
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize evidence")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("approval",type=Path);p.add_argument("snapshot",type=Path);p.add_argument("--sha256",required=True);p.add_argument("--as-of",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.approval)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.sha256):raise ValueError("baseline pin mismatch")
        b=parse(raw);s=parse(read(a.snapshot));now=day(a.as_of);r=evaluate(b,s,now);out=dict(initial=r,ready=r["ready"])
        if a.recheck:
            updated=parse(read(a.recheck));after=evaluate(b,updated,now)
            if day(updated["captured"])<=day(s["captured"]):raise ValueError("recheck must be newer")
            out.update(recheck=after,ready=after["ready"])
    except (ValueError,OSError,TypeError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
