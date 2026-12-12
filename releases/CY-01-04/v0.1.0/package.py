# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
# Automated development assistance: ChatGPT
import hashlib, pathlib, sys, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
FILES=[line.split("  ",1)[1] for line in (ROOT/"SHA256SUMS").read_text().splitlines()]+["SHA256SUMS"]
def build(out):
    with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
        for name in sorted(FILES):
            i=zipfile.ZipInfo(name,(2026,12,12,0,0,0)); i.create_system=3; i.external_attr=0o100644<<16
            z.writestr(i,(ROOT/name).read_bytes())
if __name__=="__main__":
    print("NULLIFY | Adam Joseph Rivers | CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY",file=sys.stderr)
    if len(sys.argv)!=2: raise SystemExit("Usage: python package.py output.zip")
    build(sys.argv[1])
