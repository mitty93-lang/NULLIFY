# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Reconcile planned tabletop decisions against a local exercise ledger."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"


def pairs(items):
    out = {}
    for k,v in items:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k}")
        out[k] = v
    return out


def label(s):
    return isinstance(s,str) and 0 < len(s) <= 256 and s.strip() == s


def day(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",s):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(s)


def index(items, field):
    if not isinstance(items,list) or len(items)>10000:
        raise ValueError(f"{field} must be an array with at most 10000 entries")
    out = {}
    for row in items:
        if not isinstance(row,dict) or not label(row.get("id")):
            raise ValueError(f"invalid ID in {field}")
        if row["id"] in out:
            raise ValueError(f"duplicate ID in {field}: {row['id']}")
        out[row["id"]] = row
    return out


def review(doc, as_of):
    if not isinstance(doc,dict):
        raise ValueError("expected top-level object")
    required = index(doc.get("required_decisions"),"required_decisions")
    if not required:
        raise ValueError("required_decisions must be nonempty")
    ledger = index(doc.get("recorded_decisions"),"recorded_decisions")
    decisions = []
    for key in sorted(required.keys() | ledger.keys()):
        row = ledger.get(key)
        findings = []
        if row is None:
            findings.append("required_decision_not_recorded")
        else:
            if key not in required:
                findings.append("decision_not_in_plan")
            if row.get("outcome") not in ("made","deferred"):
                raise ValueError(f"{key}: outcome must be made or deferred")
            if not label(row.get("owner")):
                findings.append("decision_owner_missing")
            if not label(row.get("evidence_ref")):
                findings.append("decision_evidence_missing")
            follow = row.get("follow_up")
            if follow is not None and not isinstance(follow,dict):
                raise ValueError(f"{key}: follow_up must be an object")
            if row["outcome"]=="deferred" and follow is None:
                findings.append("deferred_without_follow_up")
            if follow is not None:
                status = follow.get("status")
                if status not in ("open","closed"):
                    raise ValueError(f"{key}: follow_up status must be open or closed")
                due = day(follow["due_on"]) if follow.get("due_on") is not None else None
                if status=="open":
                    if not label(follow.get("owner")):
                        findings.append("follow_up_owner_missing")
                    if due is None:
                        findings.append("follow_up_due_date_missing")
                    elif due<as_of:
                        findings.append("follow_up_overdue")
        decisions.append({"id":key,"outcome":row["outcome"] if row else "not_recorded",
                          "in_plan":key in required,"findings":findings})
    return {"as_of":as_of.isoformat(),"required_count":len(required),"recorded_count":len(ledger),
            "required_recorded_count":len(required.keys() & ledger.keys()),
            "decisions_with_findings":sum(bool(d["findings"]) for d in decisions),"decisions":decisions}


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ledger",type=Path)
    ap.add_argument("--as-of",required=True)
    args=ap.parse_args(argv)
    try:
        if not args.ledger.is_file():
            raise ValueError("ledger must be a regular file")
        with args.ledger.open("rb") as stream:
            raw=stream.read(4*1024*1024+1)
        if len(raw)>4*1024*1024:
            raise ValueError("ledger exceeds 4 MiB")
        result=review(json.loads(raw.decode("utf-8-sig"),object_pairs_hook=pairs),day(args.as_of))
    except (OSError,ValueError,RecursionError) as exc:
        print(f"invalid ledger: {exc}",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 1 if result["decisions_with_findings"] else 0


if __name__=="__main__":
    sys.exit(main())
