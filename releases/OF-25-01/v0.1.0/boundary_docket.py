"""Review agency-owned and inherited cloud control evidence offline."""
import argparse, datetime as dt, hashlib, json, re, sys
from pathlib import Path
AUTHOR="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}")
DIGEST=re.compile(r"[0-9a-f]{64}")
DATE=re.compile(r"\d{4}-\d{2}-\d{2}")
MAX=8*1024*1024

def exact(x,keys):
    if not isinstance(x,dict) or set(x)!=set(keys.split()):
        raise ValueError("expected keys "+keys)
    return x
def ident(x):
    if not isinstance(x,str) or not ID.fullmatch(x):
        raise ValueError("invalid reference identifier")
    return x
def day(x):
    if not isinstance(x,str) or not DATE.fullmatch(x):
        raise ValueError("expected YYYY-MM-DD")
    return dt.date.fromisoformat(x)
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError("ambiguous repeated JSON field")
        d[k]=v
    return d
def indexed(rows,keys):
    if not isinstance(rows,list) or len(rows)>30000:
        raise ValueError("expected bounded row list")
    out={}
    for row in rows:
        exact(row,keys)
        k=ident(row["id"])
        if k in out:
            raise ValueError("repeated record identifier")
        out[k]=row
    return out

def review(root):
    exact(root,"as_of boundary controls evidence")
    asof=day(root["as_of"])
    boundary=ident(root["boundary"])
    controls=indexed(root["controls"],"id service owner responsibility agency_refs provider_refs")
    evidence=indexed(root["evidence"],"id control service boundary party issued expires sha256")
    if not controls:
        raise ValueError("no controls")
    for r in evidence.values():
        for key in ("control","service","boundary"):
            ident(r[key])
        if r["party"] not in ("agency","provider"):
            raise ValueError("unknown evidence party")
        if day(r["issued"])>day(r["expires"]):
            raise ValueError("reversed evidence dates")
        if not isinstance(r["sha256"],str) or not DIGEST.fullmatch(r["sha256"]):
            raise ValueError("invalid reported evidence SHA-256")
    results=[]
    for key,c in sorted(controls.items()):
        service,owner=ident(c["service"]),ident(c["owner"])
        needed={"agency":{"agency"},"provider":{"provider"},"shared":{"agency","provider"}}
        mode=c["responsibility"]
        if not isinstance(mode,str) or mode not in needed:
            raise ValueError("invalid control responsibility")
        issues=[]
        usable={}
        for party in ("agency","provider"):
            refs=c[party+"_refs"]
            if not isinstance(refs,list) or len(refs)>300:
                raise ValueError("invalid reference list")
            refs=[ident(r) for r in refs]
            if len(set(refs))!=len(refs):
                raise ValueError("repeated evidence reference")
            if party not in needed[mode] and refs:
                issues.append({"party":party,"issue":"unexpected_party_reference"})
            good=[]
            for ref in sorted(refs):
                r=evidence.get(ref)
                if not r:
                    issue="unknown_reference"
                elif (r["control"],r["service"],r["boundary"],r["party"])!=(key,service,boundary,party):
                    issue="scope_mismatch"
                elif not day(r["issued"])<=asof<=day(r["expires"]):
                    issue="outside_valid_record_period"
                else:
                    good.append(ref)
                    continue
                issues.append({"party":party,"ref":ref,"issue":issue})
            if party in needed[mode] and not good:
                issues.append({"party":party,"issue":"required_evidence_missing"})
            usable[party]=good
        results.append({"control":key,"service":service,"owner":owner,"responsibility":mode,
                        "accepted_reference_ids":usable,"issues":issues,
                        "review_state":"hold" if issues else "evidence_ready"})
    held=sum(r["review_state"]=="hold" for r in results)
    return {"schema":"boundary-docket/v1","as_of":asof.isoformat(),"boundary":boundary,
            "reviewed":len(results),"held":held,"matrix":results}

def main():
    ap=argparse.ArgumentParser(description=__doc__,epilog=AUTHOR)
    ap.add_argument("docket",type=Path)
    a=ap.parse_args()
    try:
        with a.docket.open("rb") as f:
            raw=f.read(MAX+1)
        if len(raw)>MAX:
            raise ValueError("input exceeds 8 MiB")
        out=review(json.loads(raw.decode("utf-8"),object_pairs_hook=unique))
        out["input_sha256"]=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,RecursionError) as e:
        print("BoundaryDocket: "+str(e),file=sys.stderr)
        return 2
    print(json.dumps(out,indent=2,sort_keys=True))
    return int(out["held"]>0)
if __name__=="__main__":
    sys.exit(main())
