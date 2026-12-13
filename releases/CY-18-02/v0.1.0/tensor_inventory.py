# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Inspect explicitly supplied SafeTensors file headers, without consuming payloads."""
import argparse
import hashlib
import io
import json
import os
import stat
import sys
from pathlib import Path

CREDIT = "NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_HEADER = 8 * 1024 * 1024
MAX_U64 = (1 << 64) - 1
WIDTHS = {
    "BOOL": 1, "I8": 1, "U8": 1, "F8_E4M3": 1, "F8_E5M2": 1,
    "I16": 2, "U16": 2, "F16": 2, "BF16": 2,
    "I32": 4, "U32": 4, "F32": 4,
    "I64": 8, "U64": 8, "F64": 8,
}


def unique_pairs(pairs):
    result = {}
    for key, val in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = val
    return result


def uint(token):
    if token.startswith("-") or len(token) > 20:
        raise ValueError("expected bounded unsigned integer")
    number = int(token)
    if number > MAX_U64:
        raise ValueError("expected bounded unsigned integer")
    return number


def invalid_number(_):
    raise ValueError("only unsigned integer JSON numbers are allowed")


def check_text(value):
    if not isinstance(value, str):
        raise ValueError("expected string")
    value.encode("utf-8")


def inspect_header(stream, size, budget=MAX_HEADER):
    prefix = stream.read(8)
    if len(prefix) != 8:
        raise ValueError("missing complete header length")
    length = int.from_bytes(prefix, "little")
    if not 2 <= length <= min(MAX_HEADER, budget) or size < 8 + length:
        raise ValueError("header length outside supported bounds")
    raw = stream.read(length)
    if len(raw) != length or not raw.startswith(b"{"):
        raise ValueError("invalid header envelope")
    try:
        doc = json.loads(raw.rstrip(b" ").decode("utf-8"),
                         object_pairs_hook=unique_pairs, parse_int=uint,
                         parse_float=invalid_number, parse_constant=invalid_number)
    except RecursionError as exc:
        raise ValueError("header nesting too deep") from exc
    metadata = doc.pop("__metadata__", {})
    if not isinstance(metadata, dict):
        raise ValueError("metadata must be an object")
    for key, val in metadata.items():
        check_text(key)
        check_text(val)
    payload = size - 8 - length
    tensors = []
    for name, record in doc.items():
        check_text(name)
        if not isinstance(record, dict) or set(record) != {"dtype", "shape", "data_offsets"}:
            raise ValueError("invalid tensor descriptor")
        dtype, shape, offsets = (record[k] for k in ("dtype", "shape", "data_offsets"))
        if not isinstance(dtype, str) or dtype not in WIDTHS:
            raise ValueError("unsupported tensor dtype")
        if not isinstance(shape, list) or len(shape) > 64 or any(type(d) is not int for d in shape):
            raise ValueError("invalid tensor shape")
        if not isinstance(offsets, list) or len(offsets) != 2 or any(type(i) is not int for i in offsets):
            raise ValueError("invalid tensor offsets")
        begin, end = offsets
        if not begin <= end <= payload:
            raise ValueError("tensor offsets outside payload")
        needed = WIDTHS[dtype] if 0 not in shape else 0
        if needed:
            for d in shape:
                if needed > (end - begin) // d:
                    raise ValueError("tensor shape and byte span disagree")
                needed *= d
        if needed != end - begin:
            raise ValueError("tensor shape and byte span disagree")
        tensors.append({"name": name, "dtype": dtype, "shape": shape, "offsets": offsets})
    cursor = 0
    for t in sorted(tensors, key=lambda t: tuple(t["offsets"])):
        begin, end = t["offsets"]
        if begin != cursor:
            raise ValueError("overlapping spans or unindexed payload bytes")
        cursor = end
    if cursor != payload:
        raise ValueError("unindexed bytes at end of payload")
    return {"header_sha256": hashlib.sha256(prefix + raw).hexdigest(),
            "header_bytes": length, "declared_payload_bytes": payload,
            "metadata_field_count": len(metadata), "tensor_count": len(tensors),
            "tensors": sorted(tensors, key=lambda t: t["name"])}


def inventory(path, budget=MAX_HEADER):
    path = Path(path)
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("input must be a regular file, not a symlink")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
                 | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    with io.FileIO(fd, "rb") as stream:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("input must be a regular file")
        result = inspect_header(stream, before.st_size, budget)
        after = os.fstat(fd)
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise ValueError("input changed during inspection")
    return {"file": path.name, **result}


def main(argv=None):
    print(CREDIT, file=sys.stderr)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+")
    args = parser.parse_args(argv)
    if len(args.files) > 128:
        parser.error("at most 128 input files")
    results = []
    budget = 2 * MAX_HEADER
    for index, path in enumerate(args.files, 1):
        try:
            results.append(inventory(path, budget))
            budget -= results[-1]["header_bytes"]
        except (OSError, ValueError) as err:
            print(f"input {index}: {err.strerror if isinstance(err, OSError) else err}", file=sys.stderr)
            return 2
    print(json.dumps({"schema_version": 1, "files": results}, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
