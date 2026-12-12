# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# Copyright (c) 2026 Synthicsoft Labs LLC
# NULLIFY project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
"""Build checksummed deterministic release ZIP."""
import hashlib, sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
ROOT=Path(__file__).resolve().parent

def main():
    print('NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY', file=sys.stderr)
    files=[]
    for line in (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        expected,name=line.split('  ',1)
        p=ROOT/name
        if not p.resolve().is_relative_to(ROOT) or p.is_symlink(): raise ValueError('invalid member')
        data=p.read_bytes()
        if hashlib.sha256(data).hexdigest()!=expected: raise ValueError('checksum mismatch: '+name)
        files.append((name,data))
    files.append(('SHA256SUMS',(ROOT/'SHA256SUMS').read_bytes()))
    target=ROOT.parent/'NULLIFY-CY-01-01-v0.1.1.zip'
    with ZipFile(target,'w') as z:
        for name,data in sorted(files):
            info=ZipInfo(name,(2026,12,12,0,0,0)); info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=ZIP_DEFLATED)
    print(target)
if __name__=='__main__': main()
