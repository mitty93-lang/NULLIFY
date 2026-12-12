# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parent
out = root.parent / "NULLIFY-OF-16-08-v0.1.0.zip"
if __name__ == "__main__":
    from evidence_review import CREDIT
    import sys
    print(CREDIT, file=sys.stderr)
    with ZipFile(out, "w") as z:
        for p in sorted(root.iterdir()):
            if p.is_file():
                i = ZipInfo(p.name, (2026,12,12,0,0,0))
                i.create_system = 3
                i.external_attr = 0o100644 << 16
                z.writestr(i,p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
    print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)
