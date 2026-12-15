# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Compare saved parser coverage with a declared recurring SOC obligation."""
import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import sys

CREDIT = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY"
TOKEN = re.compile(r"[A-Za-z0-9_.:-]{1,80}")
UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")

def ident(value):
    if not isinstance(value,str) or not TOKEN.fullmatch(value):
        raise ValueError("invalid ID or revision")
    return value

def time(value):
    if not isinstance(value,str) or not UTC.fullmatch(value):
        raise ValueError("timestamp must be UTC YYYY-MM-DDTHH:MM:SSZ")
    result = datetime.fromisoformat(value[:-1] + "+00:00")
    if result.year < 1970:
        raise ValueError("timestamp must be 1970 or later")
    return result

def keyed(seq, fields):
    if not isinstance(seq,list) or len(seq)>20000:
        raise ValueError("expected an array with at most 20000 records")
    output = {}
    for x in seq:
        if not isinstance(x,dict) or set(x)!=fields:
            raise ValueError("unexpected record fields")
        key = ident(x["source"])
        if key in output:
            raise ValueError("duplicate source ID")
        output[key] = x
    return output

def continuity(data):
    if not isinstance(data,dict) or set(data)!={"as_of","expected","receipt"}:
        raise ValueError("unexpected input fields")
    as_of = time(data["as_of"])
    expected = keyed(data["expected"],{"source","revision","max_age_minutes"})
    observed = keyed(data["receipt"],{"source","revision","observed_at","parsed","seen"})
    if not expected:
        raise ValueError("at least one source obligation is required")
    for row in expected.values():
        ident(row["revision"])
        if type(row["max_age_minutes"]) is not int or not 1 <= row["max_age_minutes"] <= 525600:
            raise ValueError("invalid freshness bound")
    for row in observed.values():
        ident(row["revision"])
        if time(row["observed_at"])>as_of:
            raise ValueError("future coverage receipt")
        if any(type(row[name]) is not int for name in ("seen","parsed")) or not 0<=row["parsed"]<=row["seen"]<=10**12:
            raise ValueError("invalid parsed/seen counters")
    findings, healthy = [], []
    for source,p in sorted(expected.items()):
        r = observed.get(source)
        reasons = []
        if r is None:
            reasons.append("missing_receipt")
        else:
            if r["revision"]!=p["revision"]:
                reasons.append("revision_mismatch")
            if as_of-time(r["observed_at"])>timedelta(minutes=p["max_age_minutes"]):
                reasons.append("stale_receipt")
            if not r["seen"]:
                reasons.append("no_traffic_observed")
            elif r["parsed"]!=r["seen"]:
                reasons.append("parser_failures")
        if reasons:
            findings.append({"source":source,"findings":reasons})
        else:
            healthy.append(source)
    for source in sorted(observed.keys()-expected.keys()):
        findings.append({"source":source,"findings":["unregistered_source"]})
    return {"as_of":data["as_of"],"healthy":healthy,"findings":findings}

def object_pairs(pairs):
    result = dict(pairs)
    if len(result)!=len(pairs):
        raise ValueError("duplicate JSON field")
    return result

def main(argv=None):
    print(CREDIT,file=sys.stderr)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot",type=Path)
    args=parser.parse_args(argv)
    try:
        with args.snapshot.open("rb") as file:
            raw=file.read(8*1024*1024+1)
        if len(raw)>8*1024*1024:
            raise ValueError("snapshot exceeds 8 MiB")
        report=continuity(json.loads(raw.decode("utf-8"),object_pairs_hook=object_pairs))
    except (OSError,ValueError,RecursionError) as error:
        print("Input rejected: "+str(error),file=sys.stderr)
        return 2
    print(json.dumps(report,sort_keys=True))
    return bool(report["findings"])

if __name__=="__main__":
    sys.exit(main())
