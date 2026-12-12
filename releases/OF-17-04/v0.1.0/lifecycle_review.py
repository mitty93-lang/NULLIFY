# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Review dates, ownership and open actions in an offline device lifecycle register."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_BYTES = 4 * 1024 * 1024


def strict_pairs(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key: {k}")
        obj[k] = v
    return obj


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def text(value):
    return isinstance(value, str) and 0 < len(value) <= 200 and value.strip() == value


def day(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"{label} must be YYYY-MM-DD")
    return date.fromisoformat(value)


def due_flags(when, as_of, window, past, soon):
    gap = (when - as_of).days
    return [past] if gap < 0 else [soon] if gap <= window else []


def review(doc, as_of, window):
    if not isinstance(doc, dict) or not isinstance(doc.get("devices"), list) or not 1 <= len(doc["devices"]) <= 5000:
        raise ValueError("expected 1 to 5000 device records")
    if type(window) is not int or not 0 <= window <= 366:
        raise ValueError("review window must be 0 to 366 days")
    outputs = {}
    for row in doc["devices"]:
        if not isinstance(row, dict) or not text(row.get("id")):
            raise ValueError("device record requires an ID")
        key = row["id"]
        if key in outputs:
            raise ValueError(f"duplicate device ID: {key}")
        flags = []
        if row.get("update_owner") in (None, ""):
            flags.append("update_owner_missing")
        elif not text(row["update_owner"]):
            raise ValueError(f"{key}: invalid update_owner")
        if row.get("support_through") is None:
            flags.append("support_date_missing")
        else:
            when = day(row["support_through"], f"{key} support_through")
            flags += due_flags(when, as_of, window, "support_ended", "support_ends_within_window")

        actions = row.get("actions")
        if not isinstance(actions, list):
            raise ValueError(f"{key}: actions must be an array")
        seen = set()
        flagged = []
        for action in actions:
            if not isinstance(action, dict) or not text(action.get("id")):
                raise ValueError(f"{key}: action requires an ID")
            aid = action["id"]
            if aid in seen:
                raise ValueError(f"{key}: duplicate action ID: {aid}")
            seen.add(aid)
            status = action.get("status")
            if status not in ("open", "closed"):
                raise ValueError(f"{key}/{aid}: expected open or closed")
            af = []
            owner = action.get("owner")
            if owner not in (None, "") and not text(owner):
                raise ValueError(f"{key}/{aid}: invalid owner")
            when = (day(action["due_on"], f"{key}/{aid} due_on")
                    if action.get("due_on") is not None else None)
            if status == "open":
                if owner in (None, ""):
                    af.append("action_owner_missing")
                if when is None:
                    af.append("action_due_date_missing")
                else:
                    af += due_flags(when, as_of, window, "action_overdue", "action_due_within_window")
            if af:
                flagged.append({"id": aid, "findings": af})
        outputs[key] = {"id": key, "findings": flags, "flagged_actions": sorted(flagged,key=lambda a:a["id"])}
    rows = [outputs[k] for k in sorted(outputs)]
    return {"as_of": as_of.isoformat(), "window_days": window, "devices": rows,
            "device_count": len(rows),
            "devices_with_findings": sum(bool(x["findings"] or x["flagged_actions"]) for x in rows)}


def main(argv=None):
    print(CREDIT, file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("register", type=Path)
    ap.add_argument("--as-of", required=True, help="report date, YYYY-MM-DD")
    ap.add_argument("--window", type=int, default=30, help="forward window in days, inclusive; default 30")
    args = ap.parse_args(argv)
    try:
        if not args.register.is_file():
            raise ValueError("register must be a regular file")
        with args.register.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("register exceeds 4 MiB")
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=strict_pairs, parse_constant=invalid_constant)
        result = review(data, day(args.as_of, "--as-of"), args.window)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"invalid register: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["devices_with_findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
