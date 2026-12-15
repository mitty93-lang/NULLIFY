# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compile explicit enum-only mappings across approved offline security sources."""
import argparse,json,re,sys
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
def fields(x,k):
    if not isinstance(x,dict) or set(x)!=set(k.split()):raise ValueError("unexpected fields")
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",x):raise ValueError("invalid opaque label")
    return x
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def compile_contract(x):
    fields(x,"contract sources")
    if not isinstance(x["contract"],dict) or not 1<=len(x["contract"])<=64:raise ValueError("invalid contract size")
    contract={}
    for k,v in x["contract"].items():
        if not isinstance(v,list) or not 1<=len(v)<=128:raise ValueError("invalid allowed values")
        vals=list(map(ident,v))
        if len(set(vals))!=len(vals):raise ValueError("duplicate value")
        contract[ident(k)]=set(vals)
    if not isinstance(x["sources"],dict) or not 1<=len(x["sources"])<=500:raise ValueError("invalid sources")
    out={}
    for k,s in x["sources"].items():
        fields(s,"revision owner fields")
        ident(s["revision"]);ident(s["owner"])
        if not isinstance(s["fields"],dict) or s["fields"].keys()!=contract.keys():raise ValueError("source lacks contract fields")
        used=set()
        for field,rule in s["fields"].items():
            fields(rule,"input values")
            name=ident(rule["input"])
            if name in used or not isinstance(rule["values"],dict) or not 1<=len(rule["values"])<=128:
                raise ValueError("ambiguous source mapping")
            used.add(name)
            for value,result in rule["values"].items():
                ident(value)
                if ident(result) not in contract[field]:raise ValueError("output outside approved contract")
        out[ident(k)]=s
    return out
def convert(config,records):
    sources=compile_contract(config)
    if not isinstance(records,list) or not 1<=len(records)<=50000:raise ValueError("invalid record count")
    accepted=[];held=[]
    for i,row in enumerate(records):
        fields(row,"source revision data")
        s=sources.get(ident(row["source"]));rev=ident(row["revision"])
        data=row["data"]
        if not isinstance(data,dict) or len(data)>256:raise ValueError("invalid input row")
        if not s or rev!=s["revision"]:held.append(dict(row=i,status="unknown_source_revision"));continue
        normalized={};bad=[]
        for k,r in sorted(s["fields"].items()):
            v=data.get(r["input"])
            if not isinstance(v,str) or v not in r["values"]:bad.append(k)
            else:normalized[k]=r["values"][v]
        if bad:held.append(dict(row=i,status="unmapped_contract_field",fields=bad))
        else:accepted.append(dict(row=i,source=row["source"],owner=s["owner"],values=normalized))
    return {"schema":"event-bridge-map/v1","normalized":accepted,"held":held}
def load(path):
    with path.open("rb") as f:b=f.read(8388609)
    if len(b)>8388608:raise ValueError("file too large")
    return json.loads(b.decode(),object_pairs_hook=unique)
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog=CREDIT)
    p.add_argument("mapping",type=Path);p.add_argument("records",type=Path)
    a=p.parse_args();print("Created by "+CREDIT,file=sys.stderr)
    try:
        o=convert(load(a.mapping),load(a.records));print(json.dumps(o,indent=2));return int(bool(o["held"]))
    except (OSError,ValueError,RecursionError) as e:print("EventBridgeMap: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
