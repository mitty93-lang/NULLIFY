# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Score saved defensive tabletop observations against weighted role rubrics."""
import argparse,json,re,sys
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def shape(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()):raise ValueError("unexpected fields")
def rows(x,n):
    if not isinstance(x,list) or len(x)>n:raise ValueError("expected bounded records")
    return x
def audit(d):
    shape(d,"pass_percent roles participants assessments")
    threshold=d["pass_percent"];roles=d["roles"]
    if type(threshold) is not int or not 0<=threshold<=100:raise ValueError("invalid threshold")
    if not isinstance(roles,dict) or not 1<=len(roles)<=500:raise ValueError("missing or invalid roles")
    for role,skills in roles.items():
        word(role)
        if not isinstance(skills,dict) or not 1<=len(skills)<=100:raise ValueError("missing or invalid skills")
        for skill,r in skills.items():
            word(skill);shape(r,"weight mandatory")
            if type(r["weight"]) is not int or not 1<=r["weight"]<=100 or type(r["mandatory"]) is not bool:
                raise ValueError("invalid skill rule")
    people={}
    for x in rows(d["participants"],10000):
        shape(x,"id role");pid=word(x["id"]);role=word(x["role"])
        if pid in people or role not in roles:raise ValueError("duplicate participant or unknown role")
        people[pid]=role
    if not people or sum(len(roles[r]) for r in people.values())>200000:raise ValueError("invalid assessment scope")
    evidence={}
    for x in rows(d["assessments"],30000):
        shape(x,"id skill passed receipt");pid=word(x["id"]);skill=word(x["skill"]);word(x["receipt"]); k=(pid,skill)
        if pid not in people or skill not in roles[people[pid]] or type(x["passed"]) is not bool or k in evidence:
            raise ValueError("unknown or duplicate assessment")
        evidence[k]=x
    output=[]
    for pid,role in sorted(people.items()):
        missing=[];failed=[];receipts={};weight=passed=0
        for sk,r in sorted(roles[role].items()):
            weight+=r["weight"]; e=evidence.get((pid,sk))
            if e is None:missing.append(sk);continue
            receipts[sk]=e["receipt"]
            if e["passed"]:passed+=r["weight"]
            elif r["mandatory"]:failed.append(sk)
        status="incomplete" if missing else "needs_coaching" if failed or 100*passed<threshold*weight else "ready"
        output.append(dict(id=pid,role=role,status=status,passed_weight=passed,total_weight=weight,unobserved=missing,mandatory_failures=failed,receipts=receipts))
    return dict(pass_percent=threshold,participants=output,review_needed=any(x["status"]!="ready" for x in output))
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
        r=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(r,sort_keys=True));return int(r["review_needed"])
if __name__=="__main__":sys.exit(main())
