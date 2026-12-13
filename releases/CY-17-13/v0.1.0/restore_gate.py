# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Evaluate recorded OT restore rehearsal evidence without performing a restore."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
STAMP = "%Y-%m-%dT%H:%M:%SZ"
MAX_BYTES = 8 * 1024 * 1024
MAX_RECORDS = 30_000


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def read(path):
    p = Path(path)
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError("expected a regular non-symlink input")
    fd = os.open(p, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
                 | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("expected a regular input")
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input exceeds 8 MiB")
    return json.loads(raw, object_pairs_hook=unique), hashlib.sha256(raw).hexdigest()


def stamp(value):
    point = datetime.strptime(value, STAMP)
    if point.strftime(STAMP) != value:
        raise ValueError("expected whole-second UTC timestamp")
    return point


def fields(record, names):
    if type(record) is not dict or set(record) != set(names.split()):
        raise ValueError("unexpected record fields")


def ident(value):
    if type(value) is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", value):
        raise ValueError("expected an opaque identifier")
    return value


def digest(value):
    if type(value) is not str or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError("expected lowercase SHA-256")
    return value


def records(value):
    if type(value) is not list or len(value) > MAX_RECORDS:
        raise ValueError("expected an array of at most 30000 records")
    return value


def limit(value):
    if type(value) is not int or not 0 <= value <= 31536000:
        raise ValueError("threshold must be whole seconds from 0 to 31536000")
    return value


def seconds(later, earlier):
    return int((later - earlier).total_seconds())


def evaluate(policy, evidence, as_of_text):
    as_of = stamp(as_of_text)
    fields(policy, "assets")
    fields(evidence, "rehearsals")
    needs = {}
    for row in records(policy["assets"]):
        fields(row, "asset baseline bundle_sha256 max_age_seconds rto_seconds rpo_seconds")
        a = ident(row["asset"])
        if a in needs:
            raise ValueError("duplicate policy asset")
        needs[a] = (ident(row["baseline"]), digest(row["bundle_sha256"]),
                    *(limit(row[x]) for x in ("max_age_seconds","rto_seconds","rpo_seconds")))
    if not needs:
        raise ValueError("at least one policy asset is required")

    IDs = set()
    latest = {}
    incompatible = dict.fromkeys(needs, 0)
    for row in records(evidence["rehearsals"]):
        fields(row, "asset baseline bundle_sha256 exercise_id incident_at restored_point_at finished_at outcome")
        a, ex = ident(row["asset"]), ident(row["exercise_id"])
        if a not in needs or ex in IDs:
            raise ValueError("unknown asset or duplicate exercise identifier")
        IDs.add(ex)
        base, bundle = ident(row["baseline"]), digest(row["bundle_sha256"])
        incident, finished = stamp(row["incident_at"]), stamp(row["finished_at"])
        outcome = row["outcome"]
        if outcome not in ("success","failed") or not incident <= finished <= as_of:
            raise ValueError("invalid outcome or chronology")
        point = row["restored_point_at"]
        if outcome == "success":
            point = stamp(point)
            if point > incident:
                raise ValueError("recovery point follows simulated incident")
        elif point is not None:
            raise ValueError("failed exercise must omit the recovery point using null")
        if (base,bundle) != needs[a][:2]:
            incompatible[a] += 1
            continue
        selected = latest.get(a)
        if selected is None or finished > selected[0]:
            latest[a] = (finished, [ex], outcome, seconds(finished,incident),
                         seconds(incident,point) if point is not None else None)
        elif finished == selected[0]:
            selected[1].append(ex)

    counts = {"meets_objectives":0,"review_required":0}
    result = []
    for a, (base,bundle,age_limit,rto,rpo) in sorted(needs.items()):
        out = {"asset":a,"baseline":base,"expected_bundle_sha256":bundle,
               "incompatible_receipts":incompatible[a],"reasons":[]}
        reasons = out["reasons"]
        if a not in latest:
            reasons.append("no_compatible_rehearsal")
        else:
            finished, ids, outcome, elapsed, loss = latest[a]
            if len(ids) != 1:
                out["competing_exercise_ids"] = sorted(ids)
                reasons.append("latest_rehearsal_ambiguous")
            else:
                age = seconds(as_of,finished)
                out.update(exercise_id=ids[0],evidence_age_seconds=age,
                           restore_duration_seconds=elapsed,recovery_point_loss_seconds=loss)
                if age > age_limit:
                    reasons.append("stale_rehearsal")
                if outcome == "failed":
                    reasons.append("last_rehearsal_failed")
                if elapsed > rto:
                    reasons.append("rto_exceeded")
                if loss is not None and loss > rpo:
                    reasons.append("rpo_exceeded")
        state = "review_required" if reasons else "meets_objectives"
        out["status"] = state
        counts[state] += 1
        result.append(out)
    return {"schema_version":1,"as_of":as_of_text,"counts":counts,"assets":result}


def main(argv=None):
    print(CREDIT, file=sys.stderr)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("policy")
    p.add_argument("evidence")
    p.add_argument("--as-of", required=True)
    p.add_argument("--require-qualified", action="store_true")
    a = p.parse_args(argv)
    try:
        pol, ps = read(a.policy)
        ev, es = read(a.evidence)
        result = evaluate(pol, ev, a.as_of)
        result["input_sha256"] = {"policy":ps,"evidence":es}
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        p.exit(2, f"{exc}\n")
    print(json.dumps(result, sort_keys=True, indent=2))
    return 3 if a.require_qualified and result["counts"]["review_required"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
