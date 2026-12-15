# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Evaluate owner-approved saved SARIF analysis coverage for one exact build."""
import argparse,hashlib,hmac,json,os,re,stat,sys
from datetime import date
from pathlib import Path
LEVELS={"none":0,"note":1,"warning":2,"error":3}
def string(x,p):
    if not isinstance(x,str) or not re.fullmatch(p,x):raise ValueError("invalid identifier or encoding")
    return x
def word(x):return string(x,r"[A-Za-z0-9_.:-]{1,80}")
def sha(x):return string(x,r"[0-9a-f]{64}")
def day(x):return date.fromisoformat(string(x,r"[0-9]{4}-[0-9]{2}-[0-9]{2}"))
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("invalid evidence shape")
def pairs(p):
    d=dict(p)
    if len(d)!=len(p):raise ValueError("duplicate JSON key")
    return d
def read(p,expected,n=4194304):
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("expected regular file")
        data=f.read(n+1)
    if len(data)>n:raise ValueError("evidence exceeds byte limit")
    if not hmac.compare_digest(sha(expected),hashlib.sha256(data).hexdigest()):raise ValueError("evidence pin mismatch")
    return json.loads(data,object_pairs_hook=pairs)
def sarif(d,tool):
    if not isinstance(d,dict) or d.get("version")!="2.1.0" or not isinstance(d.get("runs"),list) or len(d["runs"])!=1:raise ValueError("expected one SARIF 2.1.0 run")
    run=d["runs"][0]
    if not isinstance(run,dict):raise ValueError("invalid run")
    tr=run.get("tool")
    if not isinstance(tr,dict) or not isinstance(tr.get("driver"),dict) or tr["driver"].get("name")!=tool:raise ValueError("wrong analyzer identity")
    inv=run.get("invocations");rows=run.get("results")
    if not isinstance(inv,list) or len(inv)!=1 or not isinstance(inv[0],dict) or type(inv[0].get("executionSuccessful")) is not bool:
        raise ValueError("missing explicit execution status")
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError("invalid result list")
    out={}
    for r in rows:
        if not isinstance(r,dict):raise ValueError("invalid result")
        rule=word(r.get("ruleId")); v=r.get("level");fps=r.get("partialFingerprints")
        if not isinstance(v,str) or v not in LEVELS or not isinstance(fps,dict):raise ValueError("result needs explicit level and stable fingerprint")
        fp=sha(fps.get("nullifyFindingId"));key=(rule,fp)
        if key not in out or LEVELS[v]>LEVELS[out[key]]:out[key]=v
    return inv[0]["executionSuccessful"],out
def check(p,s,folder,now):
    shape(p,"schema build owner min_block max_age tools");shape(s,"schema build captured reports")
    if p["schema"]!="nullify.sarif.policy/v1" or s["schema"]!="nullify.sarif.capture/v1" or sha(p["build"])!=sha(s["build"]):raise ValueError("wrong schema or build")
    threshold=p["min_block"];age=p["max_age"];captured=day(s["captured"]);owner=word(p["owner"])
    if threshold not in ("note","warning","error") or type(age) is not int or not 0<=age<=30 or captured>now:raise ValueError("invalid policy or capture date")
    tools=p["tools"];r=s["reports"]
    if not isinstance(tools,list) or not 1<=len(tools)<=20 or not isinstance(r,dict):raise ValueError("invalid analyzer lists")
    names={string(x,r"[A-Za-z0-9_-]{1,60}") for x in tools}
    if len(names)!=len(tools) or not r.keys()<=names:raise ValueError("unexpected analyzer")
    gaps=[];blocking=[]
    if (now-captured).days>age:gaps.append("stale_capture")
    for tool in sorted(names):
        if tool not in r:
            gaps.append("missing:"+tool);continue
        ok,seen=sarif(read(folder/(tool+".sarif"),r[tool]),tool)
        if not ok:gaps.append("failed:"+tool)
        for (rule,key),v in sorted(seen.items()):
            if LEVELS[v]>=LEVELS[threshold]:blocking.append(dict(tool=tool,rule=rule,finding=key,level=v))
    return dict(build=p["build"],owner=owner,captured=s["captured"],gaps=gaps,blocking=blocking,ready=not gaps and not blocking)
def main():
    print("Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    cli=argparse.ArgumentParser(description=__doc__)
    for k in ("policy","capture","reports"):cli.add_argument(k,type=Path)
    for k in ("policy-sha256","capture-sha256","as-of"):cli.add_argument("--"+k,required=True)
    a=cli.parse_args()
    try:
        p=read(a.policy,a.policy_sha256);s=read(a.capture,a.capture_sha256)
        out=check(p,s,a.reports,day(a.as_of))
    except (OSError,ValueError,RecursionError,TypeError) as e:
        print("Rejected:",e,file=sys.stderr);return 2
    print(json.dumps(out,sort_keys=True));return int(not out["ready"])
if __name__=="__main__":sys.exit(main())
