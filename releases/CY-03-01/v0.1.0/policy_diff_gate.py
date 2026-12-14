"""Check ordered abstract firewall policy changes against an exhaustive approved matrix."""
import argparse,json,re,sys
from pathlib import Path
def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError("duplicate field")
        result[k]=v
    return result
def load(p):
    with Path(p).open("rb") as f: b=f.read(1048577)
    if len(b)>1048576:raise ValueError("file too large")
    return json.loads(b.decode(),object_pairs_hook=unique)
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("invalid object")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}",x):raise ValueError("invalid label")
    return x
def labels(x):
    if not isinstance(x,list) or not 1<=len(x)<=64:raise ValueError("invalid labels")
    a=set(map(ident,x))
    if len(a)!=len(x):raise ValueError("duplicate label")
    return a
def choice(x):
    if x not in ("allow","deny"):raise ValueError("invalid action")
    return x
def parse_expected(d):
    fields(d,"groups services expected")
    g,s=labels(d["groups"]),labels(d["services"])
    if not isinstance(d["expected"],list) or len(d["expected"])!=len(g)*len(s):raise ValueError("matrix must cover every pair")
    e={}
    for r in d["expected"]:
        fields(r,"group service action")
        a,b=ident(r["group"]),ident(r["service"])
        if a not in g or b not in s or (a,b) in e:raise ValueError("unknown or repeated matrix cell")
        e[a,b]=choice(r["action"])
    return g,s,e
def resolve(d,g,s):
    fields(d,"rules")
    if not isinstance(d["rules"],list) or len(d["rules"])>512:raise ValueError("invalid rules")
    rules=[];seen=set()
    for r in d["rules"]:
        fields(r,"id groups services action")
        k=ident(r["id"]); a=labels(r["groups"]);b=labels(r["services"])
        if k in seen or a-g or b-s:raise ValueError("unknown rule label or repeated rule ID")
        seen.add(k)
        rules.append((k,a,b,choice(r["action"])))
    return {(a,b):next(((action,k) for k,groups,services,action in rules if a in groups and b in services),("deny",None)) for a in g for b in s}
def compare(old,new,expected):
    g,s,e=parse_expected(expected)
    before,after=resolve(old,g,s),resolve(new,g,s)
    rows=[]
    for (a,b),goal in sorted(e.items()):
        prev,prev_id=before[a,b]; current,current_id=after[a,b]
        if prev!=current or current!=goal:
            rows.append({"group":a,"service":b,"before":prev,"after":current,"expected":goal,
                         "old_rule":prev_id,"new_rule":current_id,
                         "status":"unexpected_allow" if current!=goal and current=="allow" else
                                  "unexpected_deny" if current!=goal else "approved_change"})
    return {"cells_reviewed":len(e),"mismatches":sum(x["status"]!="approved_change" for x in rows),"changes_and_findings":rows}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    for n in ("before","after","expected"):p.add_argument(n)
    a=p.parse_args()
    try:
        r=compare(*map(load,(a.before,a.after,a.expected)));print(json.dumps(r,indent=2))
        return int(bool(r["mismatches"]))
    except (OSError,ValueError,RecursionError) as e:
        print("PolicyDiffGate: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
