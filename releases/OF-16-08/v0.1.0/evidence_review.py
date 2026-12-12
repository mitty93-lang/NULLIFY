# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
from datetime import date, timedelta
import json
import re
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)

def date_value(x):
    if not isinstance(x, str) or not DATE_RE.fullmatch(x):
        raise ValueError("expected date YYYY-MM-DD")
    return date.fromisoformat(x)

def safe_id(x):
    if not isinstance(x, str) or not ID_RE.fullmatch(x):
        raise ValueError("invalid identifier")
    return x

def records(doc, field):
    if not isinstance(doc, dict) or not isinstance(doc.get(field), list):
        raise ValueError(f"expected a {field} array")
    if not all(isinstance(x, dict) for x in doc[field]):
        raise ValueError(f"{field} array must contain objects")
    return doc[field]

def review(doc, as_of, due_soon_days):
    if type(due_soon_days) is not int or not 0 <= due_soon_days <= 3650:
        raise ValueError("due-soon window must be an integer from 0 to 3650")
    controls, newest, evidence_ids = {}, {}, set()
    for row in records(doc, "controls"):
        cid = safe_id(row.get("id"))
        age = row.get("max_age_days")
        if cid in controls or type(age) is not int or not 0 <= age <= 3650:
            raise ValueError("duplicate control or invalid maximum age")
        controls[cid] = age
    for row in records(doc, "evidence"):
        eid = safe_id(row.get("id"))
        cid = safe_id(row.get("control_id"))
        observed = date_value(row.get("observed_on"))
        if eid in evidence_ids or cid not in controls or observed > as_of:
            raise ValueError("duplicate evidence, unknown control or future observation")
        evidence_ids.add(eid)
        candidate = (observed, eid)
        if cid not in newest or candidate > newest[cid]:
            newest[cid] = candidate
    summary = dict(current=0, due_soon=0, stale=0, missing=0)
    output = []
    for cid in sorted(controls):
        row = {"control_id":cid,"max_age_days":controls[cid]}
        if cid not in newest:
            state = "missing"
        else:
            observed, eid = newest[cid]
            through = observed + timedelta(days=controls[cid])
            left = (through - as_of).days
            state = "stale" if left < 0 else ("due_soon" if left <= due_soon_days else "current")
            row.update(latest_evidence_id=eid, observed_on=observed.isoformat(), current_through=through.isoformat(), days_remaining=left)
        summary[state] += 1
        output.append(dict(row,status=state))
    return {"as_of":as_of.isoformat(),"due_soon_days":due_soon_days,"summary":summary,"controls":output}

def unique_keys(pairs):
    doc = {}
    for key,value in pairs:
        if key in doc:
            raise ValueError("duplicate JSON key")
        doc[key] = value
    return doc

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description="Review freshness of local compliance evidence records.")
    p.add_argument("register")
    p.add_argument("--as-of",required=True)
    p.add_argument("--due-soon-days",type=int,default=7)
    a=p.parse_args(argv)
    try:
        with open(a.register,encoding="utf-8-sig") as f:
            result=review(json.load(f,object_pairs_hook=unique_keys),date_value(a.as_of),a.due_soon_days)
    except (ValueError, OverflowError, OSError) as exc:
        print(f"evidence review: {exc}",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
