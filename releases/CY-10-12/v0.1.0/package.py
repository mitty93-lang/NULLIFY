# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from function_sentry import ATTR

if __name__ == "__main__":
    print(ATTR,file=sys.stderr)
    root=Path(__file__).resolve().parent
    out=root.parent/"NULLIFY-CY-10-12-v0.1.0.zip"
    names={"SHA256SUMS":(root/"SHA256SUMS").read_bytes()}
    for line in names["SHA256SUMS"].decode("utf-8").splitlines():
        digest,name=line.split("  ",1)
        if Path(name).name!=name or name in names or (root/name).is_symlink():
            raise ValueError("unsafe or duplicate manifest path")
        b=(root/name).read_bytes()
        if hashlib.sha256(b).hexdigest()!=digest:
            raise ValueError("manifest hash mismatch: "+name)
        names[name]=b
    with ZipFile(out,"x") as z:
        for name,b in sorted(names.items()):
            i=ZipInfo(name,(2026,12,12,0,0,0));i.create_system=3;i.external_attr=0o100644<<16
            z.writestr(i,b,compress_type=ZIP_DEFLATED,compresslevel=9)
    print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)
