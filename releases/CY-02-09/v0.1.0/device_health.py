# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Assess an offline device-management export against a declared policy."""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT = 8 * 1024 * 1024
CONTROLS = frozenset({"disk_encrypted", "secure_boot", "endpoint_protection", "firewall_enabled", "managed"})
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def unique(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate JSON property")
        d[k] = v
    return d


def nonfinite(_):
    raise ValueError("non-finite JSON literal")


def load(path):
    if not path.is_file():
        raise ValueError("input must be a regular file")
    with path.open("rb") as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("input exceeds 8 MiB")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite)


def utc(value):
    if not isinstance(value, str) or not UTC.fullmatch(value):
        raise ValueError("timestamp must have form YYYY-MM-DDTHH:MM:SSZ")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def properties(d, required, allowed):
    if not isinstance(d, dict) or not required <= d.keys() <= allowed:
        raise ValueError("missing or unexpected properties")


def policy_rules(policy):
    fields = {"required_true", "max_age_hours"}
    properties(policy, fields, fields)
    rules, hours = policy["required_true"], policy["max_age_hours"]
    if not isinstance(rules, list) or not rules or any(not isinstance(x, str) or x not in CONTROLS for x in rules) or len(set(rules)) != len(rules):
        raise ValueError("required_true must list distinct supported controls")
    if type(hours) is not int or not 1 <= hours <= 24*365:
        raise ValueError("max_age_hours must be an integer from 1 through 8760")
    return sorted(rules), timedelta(hours=hours)


def assess(policy, export, as_of):
    rules, max_age = policy_rules(policy)
    if not isinstance(export, list) or not 1 <= len(export) <= 25000:
        raise ValueError("export must contain 1 through 25000 device records")
    now = utc(as_of)
    rows, seen = [], set()
    fields = {"id", "observed_at", "controls"}
    for item in export:
        properties(item, fields, fields)
        identity = item["id"]
        if not isinstance(identity, str) or not ID.fullmatch(identity) or identity in seen:
            raise ValueError("invalid or duplicate device ID")
        seen.add(identity)
        recorded = item["observed_at"]
        stamp = utc(recorded) if recorded is not None else None
        evidence = item["controls"]
        properties(evidence, set(), CONTROLS)
        if any(v is not None and type(v) is not bool for v in evidence.values()):
            raise ValueError("control values must be boolean or null")
        freshness = ("missing_timestamp" if stamp is None else "future_timestamp" if stamp > now
                     else "stale" if now - stamp > max_age else "current")
        failed = [key for key in rules if evidence.get(key) is False]
        unknown = [key for key in rules if evidence.get(key) is None]
        # A stale or future record is not current evidence of either pass or fail.
        status = ("needs_evidence" if freshness != "current" else "noncompliant" if failed
                  else "needs_evidence" if unknown else "compliant")
        rows.append({"id": identity, "observed_at": recorded, "freshness": freshness,
                     "status": status, "reported_failed": failed, "missing_controls": unknown})
    rows.sort(key=lambda d: d["id"])
    counts = Counter(row["status"] for row in rows)
    return {"schema": "nullify.device-health-report.v1", "as_of": as_of,
            "required_true": rules, "max_age_hours": policy["max_age_hours"],
            "totals": {key: counts[key] for key in ("compliant", "noncompliant", "needs_evidence")},
            "devices": rows}


def main(argv=None):
    print(CREDIT, file=sys.stderr)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--policy", type=Path, required=True)
    p.add_argument("--export", type=Path, required=True)
    p.add_argument("--as-of", required=True, help="UTC evidence cut-off; e.g. 2026-12-12T12:00:00Z")
    a = p.parse_args(argv)
    try:
        report = assess(load(a.policy), load(a.export), a.as_of)
    except (OSError, ValueError, RecursionError) as e:
        print(f"assessment error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 1 if report["totals"]["noncompliant"] or report["totals"]["needs_evidence"] else 0


if __name__ == "__main__":
    sys.exit(main())
