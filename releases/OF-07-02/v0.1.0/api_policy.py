# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review declared OpenAPI authorization without accessing endpoints."""
import argparse,hashlib,hmac,json,re,sys
from pathlib import Path
METHODS={"get","put","post","delete","options","head","patch","trace"}
SUPPORTED={"apiKey","http","mutualTLS","oauth2","openIdConnect"}
def label(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid operation or scheme identifier")
    return x
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected policy fields")
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p):
    with p.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("document exceeds 4 MiB")
    return b
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def alternatives(x,schemes):
    if not isinstance(x,list) or len(x)>64:raise ValueError("expected bounded OpenAPI security array")
    if not x:return [frozenset()]
    opts=[]
    for req in x:
        if not isinstance(req,dict) or len(req)>32:raise ValueError("invalid security requirement")
        for name,scopes in req.items():
            if name not in schemes or not isinstance(scopes,list) or not all(isinstance(v,str) for v in scopes):raise ValueError("undefined security scheme or invalid scopes")
        opts.append(frozenset(req))
    return opts
def check(policy,d):
    shape(policy,"schema api owner operations")
    if not isinstance(d,dict) or policy["schema"]!="nullify.openapi.review/v1" or not isinstance(d.get("openapi"),str) or not re.fullmatch(r"3\.1\.[0-9]+",d["openapi"]) or d.get("x-nullify-api-id")!=label(policy["api"]):raise ValueError("unsupported document or wrong API identity")
    owner=label(policy["owner"]);planned=policy["operations"]
    if not isinstance(planned,dict) or not 1<=len(planned)<=10000:raise ValueError("invalid operation policy")
    for k,v in planned.items():
        label(k)
        if not isinstance(v,list) or len(v)>32 or any(not isinstance(a,str) for a in v) or len(set(v))!=len(v):raise ValueError("invalid required schemes")
        for a in v:label(a)
    components=d.get("components",{}); schemes=components.get("securitySchemes",{}) if isinstance(components,dict) else None
    if not isinstance(schemes,dict) or len(schemes)>256:raise ValueError("invalid scheme declarations")
    for k,v in schemes.items():
        label(k)
        if not isinstance(v,dict) or "$ref" in v or v.get("type") not in SUPPORTED:raise ValueError("unsupported scheme declaration")
    parent=alternatives(d.get("security",[]),schemes)
    paths=d.get("paths")
    if not isinstance(paths,dict) or len(paths)>10000:raise ValueError("invalid paths")
    ops={}
    for path,item in paths.items():
        if not path.startswith("/") or not isinstance(item,dict) or "$ref" in item:raise ValueError("unsupported path item")
        for method,op in item.items():
            if method not in METHODS:continue
            if not isinstance(op,dict) or "$ref" in op:raise ValueError("unsupported operation")
            k=label(op.get("operationId"))
            if k in ops:raise ValueError("duplicate operation ID")
            ops[k]=alternatives(op["security"],schemes) if "security" in op else parent
    if not ops or len(ops)>10000:raise ValueError("invalid operation scope")
    out=[]
    for k in sorted(planned.keys()|ops.keys()):
        baseline=planned.get(k);opts=ops.get(k);finding=None
        if baseline is None:finding="operation_not_in_baseline"
        elif opts is None:finding="operation_missing"
        elif baseline and any(not opt for opt in opts):finding="anonymous_alternative"
        elif baseline and any(not set(baseline)<=opt for opt in opts):finding="required_scheme_missing_from_alternative"
        elif not baseline and not any(not opt for opt in opts):finding="approved_public_operation_no_longer_public"
        if finding:out.append(dict(operation=k,finding=finding))
    return dict(api=policy["api"],owner=owner,operations=len(ops),findings=out,ready=not out)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("policy",type=Path);p.add_argument("openapi",type=Path)
    p.add_argument("--policy-sha256",required=True);p.add_argument("--recheck",type=Path);a=p.parse_args()
    try:
        raw=read(a.policy);original=read(a.openapi)
        if not re.fullmatch(r"[a-f0-9]{64}",a.policy_sha256) or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),a.policy_sha256):raise ValueError("policy pin mismatch")
        b=parse(raw);before=check(b,parse(original));out=dict(initial=before,ready=before["ready"])
        if a.recheck:
            new=read(a.recheck)
            if new==original:raise ValueError("recheck is byte-identical to initial contract")
            after=check(b,parse(new));out.update(recheck=after,ready=after["ready"])
    except (OSError,ValueError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
