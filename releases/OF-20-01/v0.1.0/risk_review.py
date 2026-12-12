# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import date

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
FIELDS = ("risk_id", "owner", "likelihood", "impact", "status", "due_date")
STATES = {"open", "in_progress", "accepted", "closed"}

def iso(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected ISO date YYYY-MM-DD")
    return date.fromisoformat(value)

def review(stream, as_of):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames is None or len(set(reader.fieldnames)) != len(reader.fieldnames) or not set(FIELDS) <= set(reader.fieldnames):
        raise ValueError("missing required columns or duplicate headers")
    seen = set()
    rows = []
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f"line {reader.line_num}: malformed row")
        rid, owner, lval, ival, status, due = (row[field].strip() for field in FIELDS)
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", rid) or rid.casefold() in seen:
            raise ValueError(f"line {reader.line_num}: invalid or duplicate risk ID")
        if lval not in "12345" or len(lval) != 1 or ival not in "12345" or len(ival) != 1 or status not in STATES:
            raise ValueError(f"line {reader.line_num}: invalid rating or status")
        seen.add(rid.casefold())
        score = int(lval) * int(ival)
        try:
            deadline = iso(due) if due else None
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: invalid due date") from exc
        active = status in {"open", "in_progress"}
        rows.append({"risk_id": rid, "score": score, "status": status, "overdue": active and deadline is not None and deadline < as_of,
                     "missing_owner": active and not owner, "missing_due_date": active and deadline is None})
    rows.sort(key=lambda row: (-row["score"], row["risk_id"].casefold()))
    statuses = Counter(row["status"] for row in rows)
    return {"as_of": as_of.isoformat(), "total": len(rows), "by_status": {s: statuses[s] for s in sorted(STATES)},
            "overdue": sum(row["overdue"] for row in rows), "missing_owner": sum(row["missing_owner"] for row in rows),
            "missing_due_date": sum(row["missing_due_date"] for row in rows), "risks": rows}

def main(argv=None):
    print(CREDIT, file=sys.stderr)
    parser = argparse.ArgumentParser(description="Review a local vCISO risk register without modifying it.")
    parser.add_argument("register")
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args(argv)
    try:
        with open(args.register, encoding="utf-8-sig", newline="") as stream:
            result = review(stream, iso(args.as_of))
    except (OSError, ValueError, csv.Error) as exc:
        print(f"risk review: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
