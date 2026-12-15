# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Review saved Namespace label evidence against an approved enforcement baseline."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
P="pod-security.kubernetes.io/enforce"
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate key")
        d[k]=v
    return d
def label(n):
    if not isinstance(n,str) or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",n):raise ValueError("invalid namespace")
    return n
def review(policy,saved):
    if not isinstance(policy,dict) or not 1<=len(policy)<=5000:raise ValueError("invalid policy count")
    if not isinstance(saved,dict) or saved.get("kind") not in ("List","NamespaceList"):raise ValueError("expected a Namespace list")
    items=saved.get("items")
    if not isinstance(items,list) or len(items)>10000:raise ValueError("invalid namespace list")
    actual={}
    for i in items:
        if not isinstance(i,dict) or i.get("kind")!="Namespace" or not isinstance(i.get("metadata"),dict):
            raise ValueError("invalid Namespace")
        m=i["metadata"];n=label(m.get("name")); labels=m.get("labels",{})
        if n in actual or not isinstance(labels,dict):raise ValueError("duplicate namespace or bad labels")
        actual[n]=labels
    rows=[]
    for n,w in sorted(policy.items()):
        label(n)
        if (not isinstance(w,dict) or set(w)!={"level","version"} or w["level"] not in ("restricted","baseline","privileged")
                or not isinstance(w["version"],str) or not re.fullmatch(r"v1\.[0-9]{1,3}",w["version"])):
            raise ValueError("invalid expectation")
        got=actual.get(n)
        state="missing_namespace" if got is None else "missing_enforcement_label" if P not in got or P+"-version" not in got else "matches" if (got[P],got[P+"-version"])==(w["level"],w["version"]) else "does_not_match"
        rows.append({"namespace":n,"state":state})
    return {"schema":"namespace-baseline/v1","scoped":rows,"held":sum(r["state"]!="matches" for r in rows)}
def load(path):
    with path.open("rb") as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError("file too large")
    return json.loads(b.decode(),object_pairs_hook=unique)
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("policy",type=Path);p.add_argument("snapshot",type=Path)
    a=p.parse_args();print("Created by "+CREDIT,file=sys.stderr)
    try:
        o=review(load(a.policy),load(a.snapshot));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as ex:print("NamespaceBaseline: "+str(ex),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
