#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
import codecs
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata

ATTR = "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY"
MAX_BYTES = 1_048_576
DISABLE = {
    "audiocapturemode": ("i", "0"),
    "audiomode": ("i", "2"),
    "camerastoredirect": ("s", ""),
    "devicestoredirect": ("s", ""),
    "drivestoredirect": ("s", ""),
    "redirectclipboard": ("i", "0"),
    "redirectcomports": ("i", "0"),
    "redirectdrives": ("i", "0"),
    "redirectlocation": ("i", "0"),
    "redirectprinters": ("i", "0"),
    "redirectsmartcards": ("i", "0"),
    "redirectwebauthn": ("i", "0"),
    "usbdevicestoredirect": ("s", ""),
}
NAME = re.compile(r"[a-z][a-z0-9 _.\-]{0,127}\Z", re.ASCII)
SECRET = {"password", "password 51", "gatewayaccesstoken", "aadaccesstoken"}
SIGNED = {"signature", "signscope"}


def read_profile(path):
    with path.open("rb") as file:
        data = file.read(MAX_BYTES + 1)
    if not data or len(data) > MAX_BYTES:
        raise ValueError("profile must have between 1 byte and 1 MiB")
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        text = data.decode("utf-16")
    else:
        text = data.decode("utf-8-sig")
    return data, parse(text)


def parse(text):
    fields = {}
    for line_number, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        if not line:
            continue
        if len(line) > 32_768 or any(unicodedata.category(c) in {"Cc", "Cf", "Cs", "Zl", "Zp"} for c in line):
            raise ValueError(f"line {line_number}: unsupported control character or line length")
        parts = line.split(":", 2)
        if len(parts) != 3:
            raise ValueError(f"line {line_number}: expected RDP property:type:value")
        label, kind, value = parts
        key = label.lower()
        if not NAME.fullmatch(key) or key != key.strip() or kind not in ("i", "s", "b"):
            raise ValueError(f"line {line_number}: invalid property label or type")
        if key in SIGNED:
            raise ValueError("signed profile requires its original publisher; no copy created")
        if key in SECRET:
            raise ValueError("profile contains a credential field; export an unsigned profile without saved credentials")
        if key in fields:
            raise ValueError(f"line {line_number}: duplicate property")
        if key in DISABLE and kind != DISABLE[key][0]:
            raise ValueError(f"line {line_number}: unsupported type for redirection setting")
        if kind == "i" and not re.fullmatch(r"-?[0-9]{1,10}", value):
            raise ValueError(f"line {line_number}: invalid integer")
        if kind == "b" and (len(value) % 2 or not re.fullmatch(r"[a-fA-F0-9]*",value)):
            raise ValueError(f"line {line_number}: invalid binary field")
        fields[key] = (label, kind, value)
    if "full address" not in fields or fields["full address"][1] != "s" or not fields["full address"][2].strip():
        raise ValueError("a nonempty full address:s: property is required")
    return fields


def changes(fields):
    return {
        name: "explicit" if name in fields and fields[name][1:] == value else
              "replace" if name in fields else "add"
        for name, value in DISABLE.items()
    }


def render(fields):
    ordered = {k: row for k, row in fields.items() if k not in DISABLE}
    ordered.update({key: (key, *definition) for key, definition in DISABLE.items()})
    text = "\r\n".join(":".join(row) for row in ordered.values()) + "\r\n"
    result = codecs.BOM_UTF16_LE + text.encode("utf-16-le")
    if len(result) > MAX_BYTES:
        raise ValueError("new profile would exceed the 1 MiB input limit")
    if any(x != "explicit" for x in changes(parse(text)).values()):
        raise ValueError("rendered settings did not pass internal verification")
    return result


def exclusive_publish(out, content):
    if out.suffix.lower() != ".rdp":
        raise ValueError("choose an output path ending in .rdp")
    if os.path.lexists(out):
        raise ValueError("output already exists; choose a new .rdp file")
    fd, staging = tempfile.mkstemp(prefix=".desklatch-",dir=out.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        try:
            os.link(staging,out)
        except FileExistsError as exc:
            raise ValueError("output already exists; no file overwritten") from exc
    finally:
        os.unlink(staging)


def main():
    print(ATTR,file=sys.stderr)
    parser=argparse.ArgumentParser(description="Audit or create a restricted RDP profile offline.")
    sub=parser.add_subparsers(dest="command",required=True)
    for mode in ("audit","harden"):
        p=sub.add_parser(mode)
        p.add_argument("profile",type=Path)
        if mode=="harden":
            p.add_argument("output",type=Path)
    a=parser.parse_args()
    try:
        data, fields=read_profile(a.profile)
        summary=changes(fields)
        report={"input_sha256":hashlib.sha256(data).hexdigest(),"controls":summary,
                "input_explicitly_restricted":all(s=="explicit" for s in summary.values())}
        if a.command=="harden":
            content=render(fields)
            exclusive_publish(a.output,content)
            report["output_sha256"]=hashlib.sha256(content).hexdigest()
            report["output_written"]=True
        print(json.dumps(report,indent=2,sort_keys=True))
        return 0 if a.command=="harden" or report["input_explicitly_restricted"] else 1
    except (OSError,ValueError) as e:
        # File operation errors expose their category and errno, not paths or profile fields.
        note=f"{type(e).__name__} (errno {e.errno})" if isinstance(e,OSError) else (
            "invalid UTF-8 or BOM-marked UTF-16 profile" if isinstance(e,UnicodeError) else str(e))
        print(f"DeskLatch: {note}",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
