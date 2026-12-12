# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Replay declared consent events into per-purpose receipts at a UTC cutoff."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

CREDIT = ("NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | "
          "https://github.com/mitty93-lang/NULLIFY")
LIMIT = 8 * 1024 * 1024
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", re.ASCII)
TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
EVENT_FIELDS = {"id", "subject", "purpose", "at", "action"}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def exact(obj, fields):
    if not isinstance(obj, dict) or obj.keys() != fields:
        raise ValueError("unexpected or missing fields")


def token(value):
    if not isinstance(value, str) or not TOKEN.fullmatch(value):
        raise ValueError("expected an opaque identifier of 1 to 80 ASCII characters")
    return value


def instant(value):
    if not isinstance(value, str) or not TIME.fullmatch(value):
        raise ValueError("expected UTC timestamp YYYY-MM-DDTHH:MM:SSZ")
    datetime.fromisoformat(value[:-1] + "+00:00")
    return value


def read(path):
    if not path.is_file():
        raise ValueError("inputs must be regular files")
    with path.open("rb") as f:
        contents = f.read(LIMIT + 1)
    if len(contents) > LIMIT:
        raise ValueError("input exceeds 8 MiB")
    return contents


def query_keys(raw):
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    exact(value, {"schema", "requests"})
    if value["schema"] != "nullify.consent-requests.v1" or not isinstance(value["requests"], list):
        raise ValueError("invalid requests")
    if not 1 <= len(value["requests"]) <= 20000:
        raise ValueError("supply between 1 and 20,000 requests")
    keys = set()
    for row in value["requests"]:
        exact(row, {"subject", "purpose"})
        key = token(row["subject"]), token(row["purpose"])
        if key in keys:
            raise ValueError("duplicate subject and purpose request")
        keys.add(key)
    return keys


def replay(raw_events, raw_queries, cutoff):
    cutoff = instant(cutoff)
    keys = query_keys(raw_queries)
    events = {}
    latest = {}
    times = set()
    for n, line in enumerate(raw_events.decode("utf-8").split("\n"), 1):
        if not line.strip():
            continue
        try:
            if len(line) > 2048:
                raise ValueError("event line exceeds 2,048 characters")
            row = json.loads(line, object_pairs_hook=unique)
            exact(row, EVENT_FIELDS)
            eid, subject, purpose = (token(row[k]) for k in ("id","subject","purpose"))
            at, action = instant(row["at"]), token(row["action"])
            if action not in {"grant", "withdraw"}:
                raise ValueError("action must be grant or withdraw")
            record = (subject, purpose, at, action)
            prior = events.get(eid)
            if prior is not None:
                if prior != record:
                    raise ValueError("event ID has conflicting content")
                continue
            if len(events) >= 50000:
                raise ValueError("ledger exceeds 50,000 distinct events")
            where = (subject, purpose, at)
            if where in times:
                raise ValueError("multiple events for one subject and purpose at the same second")
            times.add(where)
            events[eid] = record
            key = subject, purpose
            if key in keys and at <= cutoff and (key not in latest or at > latest[key][0]):
                latest[key] = (at, eid, action)
        except (ValueError, RecursionError) as exc:
            raise ValueError(f"event line {n}: {exc}") from exc
    receipts = []
    counts = dict(active=0, withdrawn=0, no_record=0)
    for subject, purpose in sorted(keys):
        row = latest.get((subject, purpose))
        state = "no_record" if row is None else ("active" if row[2] == "grant" else "withdrawn")
        counts[state] += 1
        receipts.append({"subject": subject, "purpose": purpose, "state": state,
                         "event_at": row[0] if row else None, "event_id": row[1] if row else None})
    return {"schema":"nullify.consent-receipts.v1", "as_of":cutoff,
            "ledger_sha256":hashlib.sha256(raw_events).hexdigest(),
            "requests_sha256":hashlib.sha256(raw_queries).hexdigest(),
            "counts":counts, "receipts":receipts}


def main():
    p = argparse.ArgumentParser(description=__doc__, epilog=CREDIT)
    p.add_argument("ledger", type=Path, help="explicit UTC JSONL event export")
    p.add_argument("--requests", required=True, type=Path)
    p.add_argument("--as-of", required=True)
    a = p.parse_args()
    try:
        result = replay(read(a.ledger), read(a.requests), a.as_of)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"NULLIFY: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(CREDIT, file=sys.stderr)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
