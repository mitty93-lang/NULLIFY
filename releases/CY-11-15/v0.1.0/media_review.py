# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse, json, re, sys
from datetime import date

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
METHODS={"clear","purge","destroy"}
def identifier(s):
    if not isinstance(s,str) or not re.fullmatch(r"[A-Za-z0-9][\w.-]{0,63}",s,re.ASCII):
        raise ValueError("invalid identifier")
    return s

def review(doc):
    if not isinstance(doc,dict) or not all(isinstance(doc.get(k),list) for k in ("assets","records")):
        raise ValueError("assets and records must be arrays")
    if not all(isinstance(x,dict) for x in doc["records"]):
        raise ValueError("records must contain objects")
    refs=[identifier(x) for x in doc["assets"]]
    if len(refs)!=len(set(refs)):
        raise ValueError("duplicate asset IDs")
    seen={}
    for rec in doc["records"]:
        aid=identifier(rec.get("asset_id"))
        if aid in seen:
            raise ValueError("duplicate asset record")
        fields=[]
        if rec.get("method") not in ("clear","purge","destroy"):
            fields.append("invalid_method")
        when=rec.get("performed_on")
        try:
            if not isinstance(when,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",when):
                raise ValueError("invalid date")
            date.fromisoformat(when)
        except ValueError:
            fields.append("invalid_date")
        for key in ("operator","verifier","verification_reference","disposition"):
            if not isinstance(rec.get(key),str) or not rec[key].strip():
                fields.append("missing_"+key)
        if rec.get("verification_result") not in ("pass","fail","pending"):
            fields.append("invalid_verification_result")
        elif rec["verification_result"]!="pass":
            fields.append("verification_"+rec["verification_result"])
        seen[aid]=fields
    all_ids=sorted(set(refs)|set(seen))
    known=set(refs)
    results=[{"asset_id":aid,"issues":(["unexpected_asset"] if aid not in known else [])+(seen.get(aid,["missing_record"]))} for aid in all_ids]
    return {"asset_count":len(refs),"record_count":len(seen),"needs_review":sum(bool(v["issues"]) for v in results),"results":results}

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description="Check local media sanitization record completeness.");p.add_argument("ledger");a=p.parse_args(argv)
    try:
        with open(a.ledger,encoding="utf-8-sig") as f:
            out=review(json.load(f))
    except (ValueError,OSError) as exc:
        print(f"record check: {exc}",file=sys.stderr);return 2
    print(json.dumps(out,indent=2,sort_keys=True));return 0

if __name__=="__main__":
    raise SystemExit(main())
