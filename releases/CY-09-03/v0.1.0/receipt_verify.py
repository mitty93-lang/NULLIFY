# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Verify one local artifact against an authenticated detached receipt."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"


def snapshot(path, limit):
    if not path.is_file():
        raise ValueError(f"not a regular file: {path}")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError(f"file empty or beyond size limit: {path}")
    return data


def pairs(items):
    result = {}
    for key, val in items:
        if key in result:
            raise ValueError(f"duplicate receipt key: {key}")
        result[key] = val
    return result


def parse_receipt(raw):
    row = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    if not isinstance(row, dict) or set(row) != {"schema", "name", "size", "sha256"}:
        raise ValueError("expected receipt fields schema, name, size and sha256")
    if row["schema"] != "nullify.artifact-receipt.v1":
        raise ValueError("unsupported receipt schema")
    if not isinstance(row["name"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,199}", row["name"]) or row["name"].endswith("."):
        raise ValueError("invalid receipt filename")
    if type(row["size"]) is not int or not 0 <= row["size"] < 2**63:
        raise ValueError("invalid receipt size")
    if not isinstance(row["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
        raise ValueError("expected lowercase SHA-256 digest")
    return row


def open_ssl_verify(openssl, raw, sig, pub):
    if not re.fullmatch(rb"-----BEGIN PUBLIC KEY-----\r?\n[A-Za-z0-9+/=\r\n]+-----END PUBLIC KEY-----\r?\n?", pub):
        raise ValueError("expected a PEM SubjectPublicKeyInfo public key")
    with tempfile.TemporaryDirectory(prefix="nullify-receipt-") as temp:
        d = Path(temp)
        for n, content in (("receipt.json", raw), ("receipt.sig", sig), ("public.pem", pub)):
            (d / n).write_bytes(content)
        run = subprocess.run([openssl, "dgst", "-sha256", "-verify", str(d/"public.pem"),
                              "-signature", str(d/"receipt.sig"), str(d/"receipt.json")],
                             stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
        return run.returncode == 0


def artifact_state(path, expected):
    if path.name != expected["name"]:
        return "filename_mismatch"
    if not path.is_file():
        raise ValueError("artifact must be a regular file")
    with path.open("rb") as stream:
        a = os.fstat(stream.fileno())
        if not stat.S_ISREG(a.st_mode):
            raise ValueError("artifact must be a regular file")
        if a.st_size != expected["size"]:
            return "size_mismatch"
        digest = hashlib.sha256()
        remaining = expected["size"]
        while remaining:
            chunk = stream.read(min(1024 * 1024, remaining))
            if not chunk:
                return "artifact_changed_during_read"
            remaining -= len(chunk)
            digest.update(chunk)
        b = os.fstat(stream.fileno())
        observed = (b.st_size, b.st_mtime_ns, b.st_ctime_ns)
        if observed != (a.st_size, a.st_mtime_ns, a.st_ctime_ns) or stream.read(1):
            return "artifact_changed_during_read"
    return "verified" if hmac.compare_digest(digest.hexdigest(), expected["sha256"]) else "digest_mismatch"


def main(argv=None):
    print(CREDIT, file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("artifact", type=Path)
    ap.add_argument("receipt", type=Path)
    ap.add_argument("signature", type=Path)
    ap.add_argument("public_key", type=Path)
    args = ap.parse_args(argv)
    try:
        openssl = shutil.which("openssl")
        if not openssl:
            raise ValueError("OpenSSL executable not found on PATH")
        raw = snapshot(args.receipt, 65536)
        sig = snapshot(args.signature, 8192)
        pub = snapshot(args.public_key, 32768)
        if not open_ssl_verify(openssl, raw, sig, pub):
            result = {"status":"signature_not_verified","signature_verified":False,"artifact_verified":False}
        else:
            row = parse_receipt(raw)
            state = artifact_state(args.artifact, row)
            result = {"status":state,"signature_verified":True,"artifact_verified":state=="verified",
                      "receipt_name":row["name"],"receipt_sha256":hashlib.sha256(raw).hexdigest()}
        print(json.dumps(result, sort_keys=True))
        return 0 if result["artifact_verified"] else 1
    except (ValueError, OSError, RecursionError, subprocess.TimeoutExpired) as e:
        print(f"verification error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
