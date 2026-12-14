"""Review independent conformance witnesses from saved outcome records."""
import argparse,hashlib,json,re,sys
from collections import defaultdict
from pathlib import Path
AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}")
MAX=8*1024*1024
def fields(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):
        raise ValueError("expected fields "+keys)
def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid identifier")
    return x
def records(x):
    if not isinstance(x,list) or len(x)>30000:
        raise ValueError("invalid record count")
    return x
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:
            raise ValueError("duplicate field")
        o[k]=v
    return o
def review(obj):
    fields(obj,"profile implementations checks results")
    profile=ident(obj["profile"])
    vendors={}
    for i in records(obj["implementations"]):
        fields(i,"id organization")
        key=ident(i["id"])
        if key in vendors:
            raise ValueError("duplicate implementation")
        vendors[key]=ident(i["organization"]).casefold()
    checks={}
    for c in records(obj["checks"]):
        fields(c,"id min_organizations")
        key=ident(c["id"]); n=c["min_organizations"]
        if key in checks or type(n) is not int or not 1<=n<=64:
            raise ValueError("invalid or duplicate check")
        checks[key]=n
    if not vendors or not checks:
        raise ValueError("implementations and checks are required")
    outcome=defaultdict(dict)
    for row in records(obj["results"]):
        fields(row,"check implementation reviewer outcome evidence")
        k,i,rev=map(ident,(row["check"],row["implementation"],row["reviewer"]))
        ident(row["evidence"])
        if k not in checks or i not in vendors or i in outcome[k]:
            raise ValueError("unknown check/implementation or repeated outcome")
        if row["outcome"] not in ("pass","fail","skipped"):
            raise ValueError("invalid outcome")
        outcome[k][i]=row
    reports=[]
    for k,n in sorted(checks.items()):
        valid=set()
        failures=[]
        excluded=[]
        for i,row in sorted(outcome[k].items()):
            same=row["reviewer"].casefold()==vendors[i]
            if row["outcome"]=="fail":
                failures.append(i)
            elif row["outcome"]=="skipped" or same:
                excluded.append({"implementation":i,"reason":"skipped" if row["outcome"]=="skipped" else "self_review"})
            else:
                valid.add(vendors[i])
        state="failed" if failures else "insufficient" if len(valid)<n else "witnessed"
        reports.append({"check":k,"minimum_organizations":n,"independently_witnessed_organizations":len(valid),
                        "observed_implementations":len(outcome[k]),"failed_implementations":failures,"excluded_passes_or_skips":excluded,"status":state})
    return {"schema":"witness-matrix/v1","profile":profile,"checks":reports,
            "not_witnessed":sum(x["status"]!="witnessed" for x in reports)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    p.add_argument("records",type=Path)
    a=p.parse_args()
    try:
        with a.records.open("rb") as f:
            b=f.read(MAX+1)
        if len(b)>MAX:
            raise ValueError("input exceeds 8 MiB")
        o=review(json.loads(b.decode("utf-8"),object_pairs_hook=unique))
        o["input_sha256"]=hashlib.sha256(b).hexdigest()
    except (OSError,ValueError,RecursionError) as exc:
        print("WitnessMatrix: "+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(o,sort_keys=True,indent=2))
    return int(o["not_witnessed"]>0)
if __name__=="__main__":
    sys.exit(main())
