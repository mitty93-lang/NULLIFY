"""Administrative media retirement handoff; operates only on supplied records."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys

AUTHOR = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}")
HEX = re.compile(r"[a-f0-9]{64}")
LIMIT = 16 * 1024 * 1024

def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid identifier")
    return value

def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value):
        raise ValueError("expected UTC timestamp YYYY-MM-DDTHH:MM:SSZ")
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")

def fields(obj, names):
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError("unexpected fields: expected " + names)
    return obj

def objects(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate object field")
        result[key] = value
    return result

def index(rows, keys, name):
    if not isinstance(rows, list) or len(rows) > 100000:
        raise ValueError(name + ": expected a bounded list")
    output = {}
    for row in rows:
        fields(row, keys)
        key = identifier(row["asset"])
        if key in output:
            raise ValueError(name + ": duplicate asset " + key)
        output[key] = row
    return output

def reconcile(obj, source_sha):
    fields(obj, "batch assets custody reviews")
    batch = identifier(obj["batch"])
    assets = index(obj["assets"], "asset custodian receiver required_method", "assets")
    custody = index(obj["custody"], "asset transfers", "custody")
    reviews = index(obj["reviews"], "asset performed_at method evidence_sha256 operator verified_at verifier verification validated_at validator validation", "reviews")
    if not assets:
        raise ValueError("empty retirement batch")
    if (set(custody) | set(reviews)) - set(assets):
        raise ValueError("evidence names an unregistered asset")
    rows = []
    for asset, plan in sorted(assets.items()):
        issues = []
        current = identifier(plan["custodian"])
        receiver = identifier(plan["receiver"])
        if current == receiver:
            raise ValueError("original and receiving custodians must differ")
        if plan["required_method"] not in ("clear","purge","destroy"):
            raise ValueError("invalid method in inventory")
        handed_at = None
        evidence = custody.get(asset, {}).get("transfers", [])
        if not isinstance(evidence, list) or len(evidence) > 1000:
            raise ValueError("invalid transfers list")
        for xfer in evidence:
            fields(xfer, "sender receiver at receipt")
            sent = identifier(xfer["sender"])
            to = identifier(xfer["receiver"])
            identifier(xfer["receipt"])
            at = timestamp(xfer["at"])
            if sent != current or sent == to or (handed_at is not None and at <= handed_at):
                issues.append("broken_custody_chain")
            current, handed_at = to, at
        if not evidence or current != receiver:
            issues.append("missing_receiver_handoff")
        row = reviews.get(asset)
        digest = None
        if row is None:
            issues.append("missing_review")
        else:
            digest = row["evidence_sha256"]
            if not isinstance(digest, str) or not HEX.fullmatch(digest):
                raise ValueError("evidence_sha256 must be lowercase SHA-256")
            performed, verified, validated = [timestamp(row[x]) for x in ("performed_at","verified_at","validated_at")]
            operator, verifier, validator = [identifier(row[x]) for x in ("operator","verifier","validator")]
            if not performed <= verified <= validated or (handed_at is not None and performed < handed_at):
                issues.append("inconsistent_review_timeline")
            if len({operator, verifier, validator}) != 3:
                issues.append("reviewer_independence")
            if row["method"] != plan["required_method"]:
                issues.append("method_differs_from_approved_plan")
            if row["verification"] not in ("pass","fail","pending") or row["validation"] not in ("accept","reject","pending"):
                raise ValueError("invalid review disposition")
            if row["verification"] != "pass":
                issues.append("verification_not_passed")
            if row["validation"] != "accept":
                issues.append("validation_not_accepted")
        rows.append({"asset":asset, "status":"hold" if issues else "ready_for_custodian_signoff",
                     "issues":sorted(set(issues)), "reported_evidence_sha256":digest})
    ready = sum(x["status"] != "hold" for x in rows)
    return {"schema":"retire-receipt/report/v1", "batch":batch, "input_sha256":source_sha,
            "assets":len(rows), "ready_for_custodian_signoff":ready, "held":len(rows)-ready, "results":rows}

def main():
    ap = argparse.ArgumentParser(description=__doc__, epilog=AUTHOR)
    ap.add_argument("review", type=Path, help="JSON export with asset, custody and review records")
    args = ap.parse_args()
    try:
        with args.review.open("rb") as file:
            raw = file.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("input exceeds 16 MiB")
        result = reconcile(json.loads(raw.decode("utf-8"),object_pairs_hook=objects), hashlib.sha256(raw).hexdigest())
    except (OSError, ValueError, RecursionError) as exc:
        print("RetireReceipt: " + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["held"] > 0)

if __name__ == "__main__":
    sys.exit(main())
