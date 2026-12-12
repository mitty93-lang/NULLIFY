# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Reconcile exported public certificate metadata with an IoT roster."""
import argparse
from collections import defaultdict
from datetime import datetime,timedelta
import json
from pathlib import Path
import re
import sys

CREDIT="NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
LIMIT=8*1024*1024
DEVICE=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
DIGEST=re.compile(r"[A-Fa-f0-9]{64}")
STAMP=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def unique(fields):
    out={}
    for k,v in fields:
        if k in out:
            raise ValueError("duplicate JSON property")
        out[k]=v
    return out


def load(path):
    if not path.is_file():
        raise ValueError("input must be a regular file")
    with path.open("rb") as f:
        raw=f.read(LIMIT+1)
    if len(raw)>LIMIT:
        raise ValueError("input exceeds 8 MiB")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique)


def utc(t):
    if not isinstance(t,str) or not STAMP.fullmatch(t):
        raise ValueError("timestamp must be UTC YYYY-MM-DDTHH:MM:SSZ")
    return datetime.strptime(t,"%Y-%m-%dT%H:%M:%SZ")


def device(value):
    if not isinstance(value,str) or not DEVICE.fullmatch(value):
        raise ValueError("invalid device identifier")
    return value


def digest(value):
    if not isinstance(value,str) or not DIGEST.fullmatch(value):
        raise ValueError("invalid SHA-256 fingerprint")
    return value.lower()


def rows(document,schema,key):
    if not isinstance(document,dict) or document.keys()!={"schema",key} or document["schema"]!=schema:
        raise ValueError("unsupported input schema")
    items=document[key]
    if not isinstance(items,list) or len(items)>25000:
        raise ValueError("expected at most 25000 entries in "+key)
    return items


def audit(roster,export,as_of,warning_days):
    if type(warning_days) is not int or not 0<=warning_days<=365:
        raise ValueError("warning_days must be 0 through 365")
    now=utc(as_of); window=timedelta(days=warning_days)
    expected=set()
    for name in rows(roster,"nullify.iot-roster.v1","devices"):
        name=device(name)
        if name in expected:
            raise ValueError("duplicate roster device")
        expected.add(name)
    if not expected:
        raise ValueError("roster must declare at least one device")
    inventory=defaultdict(list)
    cert_dev=defaultdict(set); key_dev=defaultdict(set); seen=set(); facts={}
    for entry in rows(export,"nullify.public-certificates.v1","certificates"):
        fields={"device_id","certificate_sha256","spki_sha256","not_before","not_after"}
        if not isinstance(entry,dict) or entry.keys()!=fields:
            raise ValueError("unexpected or missing public certificate metadata fields")
        rid=device(entry["device_id"])
        cert=digest(entry["certificate_sha256"]); key=digest(entry["spki_sha256"])
        start=utc(entry["not_before"]); final=utc(entry["not_after"])
        if final<=start:
            raise ValueError("invalid certificate validity window")
        summary=(key,start,final)
        if cert in facts and facts[cert]!=summary:
            raise ValueError("conflicting metadata for the same certificate fingerprint")
        facts[cert]=summary
        if (rid,cert) in seen:
            continue
        seen.add((rid,cert))
        status="pending" if now<start else "expired" if now>=final else "expiring" if final-now<=window else "current"
        inventory[rid].append({"certificate_sha256":cert,"spki_sha256":key,"not_before":entry["not_before"],
                               "not_after":entry["not_after"],"status":status})
        if status in ("expiring","current"):
            cert_dev[cert].add(rid); key_dev[key].add(rid)
    records=[]
    for ident in sorted(expected|inventory.keys()):
        certificates=sorted(inventory[ident],key=lambda e:e["certificate_sha256"])
        has_current=any(e["status"] in ("expiring","current") for e in certificates)
        records.append({"device_id":ident,"rostered":ident in expected,"has_current_certificate":has_current,"certificates":certificates})
    missing=[r["device_id"] for r in records if r["rostered"] and not r["has_current_certificate"]]
    unrostered=sorted(inventory.keys()-expected)
    shared_cert={k:sorted(v) for k,v in sorted(cert_dev.items()) if len(v)>1}
    shared_key={k:sorted(v) for k,v in sorted(key_dev.items()) if len(v)>1}
    expiring=sum(e["status"]=="expiring" for rec in records for e in rec["certificates"])
    return {"schema":"nullify.fleet-certificate-report.v1","as_of":as_of,"warning_days":warning_days,
            "passed":not (missing or unrostered or shared_cert or shared_key or expiring),
            "missing_current":missing,"unrostered":unrostered,"shared_current_certificate":shared_cert,
            "shared_current_public_key":shared_key,"expiring_certificates":expiring,"devices":records}


def main(argv=None):
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roster",type=Path,required=True);p.add_argument("--export",type=Path,required=True)
    p.add_argument("--as-of",required=True);p.add_argument("--warning-days",type=int,default=30)
    a=p.parse_args(argv)
    try:
        data=audit(load(a.roster),load(a.export),a.as_of,a.warning_days)
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print(f"audit error: {e}",file=sys.stderr);return 2
    print(json.dumps(data,indent=2))
    return 0 if data["passed"] else 1


if __name__=="__main__":
    sys.exit(main())
