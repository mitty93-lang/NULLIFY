# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Review recovery dependencies and deadlines from a local JSON plan."""
import argparse
from collections import defaultdict
import heapq
import json
from pathlib import Path
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_BYTES = 4 * 1024 * 1024


def strict_pairs(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def invalid_number(value):
    raise ValueError(f"invalid JSON constant: {value}")


def name(value):
    return isinstance(value, str) and 0 < len(value) <= 128 and value.strip() == value


def minute(row, field, allow_zero=False):
    val = row.get(field)
    if type(val) is not int or not (0 if allow_zero else 1) <= val <= 10_000_000:
        raise ValueError(f"{row['id']}: invalid {field}")
    return val


def review(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), list):
        raise ValueError("expected an object with a services array")
    if not 1 <= len(doc["services"]) <= 5000:
        raise ValueError("expected 1 to 5000 services")
    items = {}
    for row in doc["services"]:
        if not isinstance(row, dict) or not name(row.get("id")):
            raise ValueError("invalid service id")
        key = row["id"]
        if key in items:
            raise ValueError(f"duplicate service id: {key}")
        dep = row.get("depends_on")
        if not isinstance(dep, list) or not all(name(d) for d in dep) or len(dep) != len(set(dep)):
            raise ValueError(f"{key}: invalid dependency list")
        items[key] = (tuple(sorted(dep)), minute(row, "duration_min"), minute(row, "rto_min"),
                      minute(row, "planned_start_min", True) if "planned_start_min" in row else None)

    dependents = defaultdict(list)
    waiting = {}
    missing = {}
    results = {}
    ready = []
    for key, (deps, _, _, _) in items.items():
        waiting[key] = len(deps)
        missing[key] = sorted(d for d in deps if d not in items)
        for upstream in deps:
            if upstream in items:
                dependents[upstream].append(key)
        if not deps:
            heapq.heappush(ready, key)
    blocked_missing = {k for k, deps in missing.items() if deps}
    todo = list(blocked_missing)
    while todo:
        for downstream in dependents[todo.pop()]:
            if downstream not in blocked_missing:
                blocked_missing.add(downstream)
                todo.append(downstream)

    while ready:
        key = heapq.heappop(ready)
        deps, duration, rto, planned = items[key]
        earliest = max((results[d]["earliest_finish_min"] for d in deps), default=0)
        planned_after = max((results[d]["effective_finish_min"] for d in deps), default=0)
        effective_start = planned_after if planned is None else max(planned, planned_after)
        findings = []
        if planned is not None and planned < planned_after:
            findings.append("planned_start_before_dependency_finishes")
        if earliest + duration > rto:
            findings.append("rto_impossible_with_declared_durations")
        elif effective_start + duration > rto:
            findings.append("planned_recovery_misses_rto")
        results[key] = {"id": key, "earliest_start_min": earliest,
                        "earliest_finish_min": earliest + duration, "effective_start_min": effective_start,
                        "effective_finish_min": effective_start + duration, "rto_min": rto, "findings": findings}
        for downstream in dependents[key]:
            waiting[downstream] -= 1
            if waiting[downstream] == 0:
                heapq.heappush(ready, downstream)

    for key in sorted(items.keys() - results.keys()):
        findings = []
        if key in blocked_missing:
            findings.append("missing_dependency" if missing[key] else "upstream_dependency_missing")
        else:
            findings.append("dependency_cycle_or_downstream_of_cycle")
        results[key] = {"id": key, "rto_min": items[key][2], "missing_dependencies": missing[key],
                        "findings": findings}
    rows = [results[k] for k in sorted(results)]
    return {"services": rows, "service_count": len(rows),
            "services_with_findings": sum(bool(r["findings"]) for r in rows)}


def main(argv=None):
    print(CREDIT, file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan", type=Path)
    args = ap.parse_args(argv)
    try:
        if not args.plan.is_file():
            raise ValueError("plan must be a regular file")
        with args.plan.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("plan exceeds 4 MiB")
        out = review(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=strict_pairs,
                                parse_constant=invalid_number))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"invalid plan: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2, sort_keys=True))
    return 1 if out["services_with_findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
