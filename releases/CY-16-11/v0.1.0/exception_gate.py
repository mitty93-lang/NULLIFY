# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Audit an exported security exception and remediation register offline."""
import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

CREDIT = ("Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
LIMIT = 8 * 1024 * 1024
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
STATES = {"open", "pending", "closed"}
INPUT = {"id", "owner", "state", "approval", "remediation"}
APPROVAL = {"approver", "approved_on", "expires_on", "evidence"}
REMEDIATION = {"due_on", "completed_on", "evidence", "verified_by"}


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def read_register(path):
    if not path.is_file():
        raise ValueError("register must be a regular file")
    with path.open("rb") as src:
        raw = src.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("register exceeds 8 MiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=lambda _: reject_constant())


def reject_constant():
    raise ValueError("invalid JSON constant")


def value(row, key):
    raw = row.get(key)
    if raw is None:
        return None
    if (not isinstance(raw, str) or not raw.strip() or len(raw) > 4096
            or any(ord(c) < 32 or ord(c) == 127 for c in raw)):
        raise ValueError("invalid text in " + key)
    return raw.strip()


def day(raw):
    if not isinstance(raw, str) or DATE.fullmatch(raw) is None:
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(raw)


def day_field(row, key):
    raw = row.get(key)
    return day(raw) if raw is not None else None


def fields(row, keys):
    if not isinstance(row, dict) or set(row) - keys:
        raise ValueError("invalid register fields")
    return row


def differs(left, right):
    return bool(left and right and left.casefold() != right.casefold())


def audit(data, as_of, warn_days):
    if not isinstance(data, list) or not data:
        raise ValueError("register must be a nonempty JSON array")
    seen = set()
    results = []
    for item in data:
        r = fields(item, INPUT)
        identity, owner, state = (value(r, k) for k in ("id", "owner", "state"))
        if identity is None or identity.casefold() in seen or state not in STATES:
            raise ValueError("each record needs a unique ID and a valid state")
        seen.add(identity.casefold())
        a = fields(r.get("approval", {}), APPROVAL)
        m = fields(r.get("remediation", {}), REMEDIATION)
        approver, approval_evidence = value(a, "approver"), value(a, "evidence")
        approved, expiry = day_field(a, "approved_on"), day_field(a, "expires_on")
        due, completed = day_field(m, "due_on"), day_field(m, "completed_on")
        rem_evidence, verifier = value(m, "evidence"), value(m, "verified_by")
        if approved and expiry and expiry < approved:
            raise ValueError("approval expiry precedes approval")
        blockers, warnings = [], []
        if not owner:
            blockers.append("missing_owner")
        if not due:
            blockers.append("missing_remediation_due_date")
        if completed and completed > as_of:
            blockers.append("future_remediation_completion")
        if state == "closed":
            if not all((completed, rem_evidence, verifier)):
                blockers.append("missing_closure_evidence")
            if owner and verifier and not differs(owner, verifier):
                blockers.append("self_verified_closure")
            if due and completed and completed <= as_of and completed > due:
                warnings.append("remediation_completed_late")
        else:
            if state == "pending":
                blockers.append("approval_pending")
            if not all((approver, approved, expiry, approval_evidence)):
                blockers.append("missing_approval_evidence")
            if owner and approver and not differs(owner, approver):
                blockers.append("self_approved_exception")
            if approved and approved > as_of:
                blockers.append("future_approval")
            if expiry and expiry < as_of:
                blockers.append("approval_expired")
            elif expiry and (expiry - as_of).days <= warn_days:
                warnings.append("approval_expiring")
            if due and due < as_of:
                blockers.append("remediation_overdue")
        results.append({"id": identity, "state": state, "blockers": blockers,
                        "warnings": warnings})
    results.sort(key=lambda row: row["id"])
    counts = Counter(issue for row in results for issue in row["blockers"])
    return {"as_of": as_of.isoformat(), "records": len(results),
            "blocked_records": sum(bool(row["blockers"]) for row in results),
            "blocker_counts": dict(sorted(counts.items())), "results": results}


def main():
    print(CREDIT, file=sys.stderr)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("register", type=Path)
    p.add_argument("--as-of", required=True, help="date in YYYY-MM-DD")
    p.add_argument("--warn-days", type=int, default=14)
    args = p.parse_args()
    try:
        if not 0 <= args.warn_days <= 365:
            raise ValueError("--warn-days must be 0–365")
        result = audit(read_register(args.register), day(args.as_of), args.warn_days)
    except (OSError, ValueError, RecursionError) as err:
        print("exception gate:", err, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return int(result["blocked_records"] > 0)


if __name__ == "__main__":
    sys.exit(main())
