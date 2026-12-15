# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review normalized, saved AI gateway policy for a pre-approved release."""
import argparse,hashlib,hmac,json,re,sys
from pathlib import Path

CLASSES={"public","internal","restricted"}
LOGS={"off","metadata","content"}
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def scope(x):return tuple(label(x[k]) for k in ("gateway","revision"))
def index(rows):
    if not isinstance(rows,list) or len(rows)>20000:raise ValueError("invalid rule population")
    out={}
    for x in rows:
        shape(x,"team model class decision logging")
        k=(label(x["team"]),label(x["model"]),label(x["class"]))
        if k in out or k[2] not in CLASSES or x["decision"] not in ("allow","deny") or x["logging"] not in LOGS:raise ValueError("invalid or duplicate scoped rule")
        out[k]=(x["decision"],x["logging"])
    return out
def assess(p,s):
    shape(p,"schema gateway revision owner rules")
    shape(s,"schema gateway revision default_action default_logging rules")
    if p["schema"]!="nullify.gateway.approval/v1" or s["schema"]!="nullify.gateway.snapshot/v1" or scope(p)!=scope(s):raise ValueError("wrong gateway scope")
    owner=label(p["owner"]);a=index(p["rules"]);b=index(s["rules"])
    if not a or any(log=="content" for _,log in a.values()):raise ValueError("baseline requires non-content logging")
    if s["default_action"] not in ("allow","deny") or s["default_logging"] not in LOGS:raise ValueError("invalid default policy")
    default=[]
    if s["default_action"]!="deny":default.append("default_allows_unapproved")
    if s["default_logging"]!="metadata":default.append("default_logging_not_metadata_only")
    out=[]
    for k in sorted(a.keys()|b.keys()):
        x=a.get(k);y=b.get(k);issues=[]
        if x is None:issues.append("unapproved_rule")
        elif y is None:issues.append("missing_rule")
        else:
            if x[0]!=y[0]:issues.append("unexpected_allow" if y[0]=="allow" else "unexpected_deny")
            if x[1]!=y[1]:issues.append("logging_mismatch")
        if y is not None and y[1]=="content":issues.append("content_logging")
        if issues:out.append(dict(team=k[0],model=k[1],data_class=k[2],findings=issues))
    return dict(gateway=p["gateway"],revision=p["revision"],owner=owner,findings=out,defaults=default,ready=not out and not default)
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("oversize input")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approval",type=Path);p.add_argument("snapshot",type=Path);p.add_argument("--sha256",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        b=read(a.approval);s=read(a.snapshot)
        if not re.fullmatch(r"[a-f0-9]{64}",a.sha256) or not hmac.compare_digest(hashlib.sha256(b).hexdigest(),a.sha256):raise ValueError("policy pin mismatch")
        policy=parse(b);first=assess(policy,parse(s));out=dict(initial=first,ready=first["ready"])
        if a.recheck:
            nxt=read(a.recheck)
            if nxt==s:raise ValueError("recheck is byte-identical")
            latest=assess(policy,parse(nxt));out.update(recheck=latest,ready=latest["ready"])
    except (ValueError,OSError,TypeError,RecursionError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
