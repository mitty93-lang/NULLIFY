# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Reconcile saved custody drill approvals with assigned independent roles."""
import argparse,json,re,sys
from pathlib import Path
def word(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}",x):raise ValueError("invalid opaque ID")
    return x
def shape(x,fields):
    if not isinstance(x,dict) or set(x)!=set(fields.split()):raise ValueError("unexpected fields")
def rows(x,n):
    if not isinstance(x,list) or len(x)>n:raise ValueError("expected bounded array")
    return x
def audit(d):
    shape(d,"policy required_roles roster drills");policy=word(d["policy"])
    rr=[word(r) for r in rows(d["required_roles"],64)];roles=set(rr)
    if not roles or len(roles)!=len(rr) or "coordinator" in roles:raise ValueError("invalid role baseline")
    roster=d["roster"]
    if not isinstance(roster,dict) or not 1<=len(roster)<=10000:raise ValueError("invalid roster")
    for actor,role in roster.items():
        word(actor)
        if word(role) not in roles|{"coordinator"}:raise ValueError("unknown roster role")
    result={}
    for r in rows(d["drills"],10000):
        shape(r,"drill policy coordinator votes");k=word(r["drill"]); leader=word(r["coordinator"]);version=word(r["policy"])
        if k in result:raise ValueError("duplicate drill")
        findings=[]; approvals=set(); actors=set()
        if version!=policy:findings.append("wrong_policy")
        if roster.get(leader)!="coordinator":findings.append("wrong_coordinator_role")
        voted={}
        for x in rows(r["votes"],64):
            shape(x,"role actor approved"); role=word(x["role"]); actor=word(x["actor"])
            if type(x["approved"]) is not bool or role not in roles or role in voted:raise ValueError("invalid or duplicate approval role")
            voted[role]=(actor,x["approved"])
        for role,(actor,approved) in sorted(voted.items()):
            if actor==leader:findings.append("coordinator_self_approval:"+role)
            if roster.get(actor)!=role:findings.append("wrong_actor_role:"+role)
            if actor in actors:findings.append("reused_actor:"+role)
            actors.add(actor)
            if approved:approvals.add(role)
            else:findings.append("declined:"+role)
        for role in sorted(roles-voted.keys()):findings.append("missing:"+role)
        result[k]=dict(drill=k,claimed_approvals=len(approvals),findings=findings)
    if not result:raise ValueError("no drill records")
    return dict(policy=policy,results=[result[k] for k in sorted(result)],review_needed=any(x["findings"] for x in result.values()))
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
        result=audit(json.loads(raw.decode("utf-8"),object_pairs_hook=pairs))
    except (ValueError,OSError,RecursionError) as e:
        print("Input rejected: "+str(e),file=sys.stderr);return 2
    print(json.dumps(result,sort_keys=True));return int(result["review_needed"])
if __name__=="__main__":sys.exit(main())
