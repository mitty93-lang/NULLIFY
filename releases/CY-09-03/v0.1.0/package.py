# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

root = Path(__file__).resolve().parent
out = root.parent / "NULLIFY-CY-09-03-v0.1.0.zip"
if __name__ == "__main__":
    from receipt_verify import CREDIT
    import sys
    print(CREDIT, file=sys.stderr)
    with ZipFile(out, "w") as z:
        for n in sorted(("AUTHORS","CITATION.cff","LICENSE","NOTICE","README.md","SHA256SUMS",
                         "TEST-RESULTS.txt","package.py","receipt_verify.py","release-metadata.json",
                         "sample-public.pem","sample-receipt.json","sample-signature.b64","sample.txt",
                         "sbom.cdx.json","schema.jsonld","test_receipt_verify.py")):
            p = root / n
            if p.is_file():
                i = ZipInfo(p.name, (2026,12,12,0,0,0))
                i.create_system = 3
                i.external_attr = 0o100644 << 16
                z.writestr(i,p.read_bytes(),compress_type=ZIP_STORED)
    print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)
