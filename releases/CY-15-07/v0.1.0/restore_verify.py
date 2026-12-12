# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Verify a local restored artifact and evaluate its backup drill evidence."""
import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

CREDIT="Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
HEX=re.compile(r"[0-9a-f]{64}")
STAMP=re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def day(value):
    if not isinstance(value,str) or not STAMP.fullmatch(value):
        raise ValueError("expected a YYYY-MM-DD date")
    return date.fromisoformat(value)


def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError("duplicate receipt field")
        result[k]=v
    return result


def verify_file(path,limit):
    before=path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("artifact must be a regular, non-symlink file")
    if before.st_size>limit:
        raise ValueError("artifact exceeds configured byte limit")
    def stamp(s):
        return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    digest=hashlib.sha256()
    size=0
    with path.open("rb") as f:
        if stamp(os.fstat(f.fileno()))!=stamp(before):
            raise ValueError("artifact changed before verification")
        while chunk:=f.read(1024*1024):
            size+=len(chunk)
            if size>limit:
                raise ValueError("artifact exceeds configured byte limit")
            digest.update(chunk)
        if stamp(os.fstat(f.fileno()))!=stamp(before) or size!=before.st_size:
            raise ValueError("artifact changed during verification")
    if stamp(path.lstat())!=stamp(before):
        raise ValueError("artifact path changed during verification")
    return digest.hexdigest()


def check(receipt,artifact,as_of,drill_age,retention_days,limit):
    required={"expected_sha256","backup_created_on","restore_test_on","retention_until","isolated_restore"}
    if not isinstance(receipt,dict) or set(receipt)!=required:
        raise ValueError("invalid restore receipt fields")
    expected=receipt["expected_sha256"]
    if not isinstance(expected,str) or not HEX.fullmatch(expected) or type(receipt["isolated_restore"]) is not bool:
        raise ValueError("invalid SHA-256 or isolated_restore flag")
    if not 0<=drill_age<=36500 or not 0<=retention_days<=36500 or not 1<=limit<=2**50:
        raise ValueError("review bounds out of range")
    created,restored,retain=(day(receipt[k]) for k in ("backup_created_on","restore_test_on","retention_until"))
    if restored<created or retain<created or restored>as_of:
        raise ValueError("inconsistent receipt dates")
    age=(as_of-restored).days
    remaining=(retain-as_of).days
    checks={"artifact_sha256_match":verify_file(artifact,limit)==expected,
            "isolation_recorded":receipt["isolated_restore"],"drill_age_within_policy":age<=drill_age,
            "declared_retention_meets_policy":remaining>=retention_days}
    return {"schema":"nullify.backup-restore-evidence.v1","as_of":as_of.isoformat(),
            "drill_age_days":age,"declared_retention_days_remaining":remaining,
            "checks":checks,"passed":all(checks.values())}


def load(path):
    if not path.is_file():
        raise ValueError("receipt must be a regular file")
    with path.open("rb") as f:
        raw=f.read(65537)
    if len(raw)>65536:
        raise ValueError("receipt exceeds 64 KiB")
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique)


def main():
    print(CREDIT,file=sys.stderr)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipt",type=Path);p.add_argument("artifact",type=Path)
    p.add_argument("--as-of",required=True);p.add_argument("--max-drill-age",type=int,default=90)
    p.add_argument("--min-retention",type=int,default=30);p.add_argument("--max-bytes",type=int,default=32*2**30)
    a=p.parse_args()
    try:
        report=check(load(a.receipt),a.artifact,day(a.as_of),a.max_drill_age,a.min_retention,a.max_bytes)
    except (ValueError,OSError,RecursionError) as e:
        print(f"verification rejected: {e}",file=sys.stderr)
        return 2
    print(json.dumps(report,sort_keys=True,indent=2))
    return 0 if report["passed"] else 1

if __name__=="__main__":
    sys.exit(main())
