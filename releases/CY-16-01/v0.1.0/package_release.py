# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Deterministic source package build; no network."""
from pathlib import Path
import hashlib, sys, zipfile
ROOT=Path(__file__).resolve().parent
FILES=("README.md","PROVENANCE.md","NOTICE","CITATION.cff","LICENSE-SYNTHICSOFT-ATTRIBUTION",
       "catalogue-selection.json","grcdesk.py","test_grcdesk.py","demo.py","package_release.py",
       "examples/register.json","examples/retention-note.txt","upstream/policy_line.py",
       "upstream/evidence_binder.py","upstream/evidence_review.py","upstream/board_pulse.py","verification.json")
def main(out):
    payload={n:(ROOT/n).read_bytes() for n in FILES}
    payload["SHA256SUMS"]=("\n".join(f"{hashlib.sha256(b).hexdigest()}  {n}" for n,b in sorted(payload.items()))+"\n").encode()
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(payload.items()):
            i=zipfile.ZipInfo(n,(2026,12,23,0,0,0));i.external_attr=0o100644<<16
            i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    print(hashlib.sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':main(sys.argv[1])
