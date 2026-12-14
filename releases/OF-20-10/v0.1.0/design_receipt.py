"""Reconcile architecture decision handover against saved implementation receipts."""
import argparse, hashlib,json,re,sys
from pathlib import Path

def ident(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",s):
        raise ValueError("invalid identifier")
    return s
def fields(x,n):
    if not isinstance(x,dict) or set(x)!=set(n.split()): raise ValueError("unexpected fields")
def index(rows,n):
    if not isinstance(rows,list) or len(rows)>20000: raise ValueError("invalid record list")
    d={}
    for x in rows:
        fields(x,n); k=ident(x["id"])
        if k in d: raise ValueError("duplicate record")
        d[k]=x
    return d
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def review(doc):
    fields(doc,"decisions requirements")
    ds=index(doc["decisions"],"id owner requirements")
    rs=index(doc["requirements"],"id implementer reviewer evidence")
    if not ds: raise ValueError("register is empty")
    for r in rs.values():
        ident(r["implementer"])
        for k in ("reviewer","evidence"):
            if r[k] is not None: ident(r[k])
    referenced=set(); items=[]
    for k,x in sorted(ds.items()):
        owner=ident(x["owner"])
        if not isinstance(x["requirements"],list) or len(x["requirements"])>500: raise ValueError("invalid references")
        ids=[ident(s) for s in x["requirements"]]
        if len(set(ids))!=len(ids): raise ValueError("duplicate reference")
        referenced.update(ids)
        flags=[]
        if not ids: flags.append({"issue":"unmapped"})
        for key in sorted(ids):
            r=rs.get(key)
            issues=[]
            if r is None: issues.append("unknown_requirement")
            else:
                if r["reviewer"] is None: issues.append("missing_reviewer")
                elif r["reviewer"].casefold() in {r["implementer"].casefold(),owner.casefold()}: issues.append("not_independent")
                if r["evidence"] is None: issues.append("missing_evidence")
            flags.extend({"issue":issue,"requirement":key} for issue in issues)
        items.append({"decision":k,"owner":owner,"requirements":sorted(ids),"flags":flags})
    return {"schema":"design-receipt/v1","decisions":items,"orphan_requirements":sorted(rs.keys()-referenced),
            "decisions_to_review":sum(bool(x["flags"]) for x in items)}
def main():
    p=argparse.ArgumentParser(description=__doc__,epilog="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC")
    p.add_argument("register",type=Path)
    try:
        with p.parse_args().register.open("rb") as f: b=f.read(8*1024*1024+1)
        if len(b)>8*1024*1024: raise ValueError("input too large")
        o=review(json.loads(b.decode(),object_pairs_hook=unique))
        o["input_sha256"]=hashlib.sha256(b).hexdigest()
        print(json.dumps(o,indent=2,sort_keys=True))
        return int(bool(o["decisions_to_review"] or o["orphan_requirements"]))
    except (OSError,ValueError,RecursionError) as e:
        print("DesignReceipt: "+str(e),file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
