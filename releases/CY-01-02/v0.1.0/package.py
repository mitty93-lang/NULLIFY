# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Synthicsoft Labs LLC; NULLIFY creator Adam Joseph Rivers.
"""Build a deterministic source ZIP from the checksummed release contents."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent

def main():
    files = []
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ', 1)
        if Path(name).name != name or name in ('', '.', '..', 'SHA256SUMS'):
            raise ValueError('invalid archive member')
        data = (ROOT / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError('checksum mismatch: ' + name)
        files.append((name, data))
    files.append(('SHA256SUMS', (ROOT / 'SHA256SUMS').read_bytes()))
    target = ROOT.parent / 'NULLIFY-CY-01-02-v0.1.0.zip'
    with ZipFile(target, 'w') as z:
        for name, data in sorted(files):
            info = ZipInfo(name, (2026, 12, 12, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED)
    print(target)

if __name__ == '__main__': main()
