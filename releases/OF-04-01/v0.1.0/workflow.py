# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    ids=[(f"seat-{i}",a) for i in range(8) for a in ("billing","office","support")]
    return dict(as_of="2026-12-15",seats=[dict(person=k,application=a,owner="identity",enrollment_revision="r2",max_drill_age_days=30) for k,a in ids],
                receipts=[dict(person=k,application=a,enrollment_revision="r2",enrolled=True,recovery_drill_date="2026-11-15",receipt="export-note") for k,a in ids])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"evidence"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("enrollment_proof.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["review"])==24
        x["receipts"][0]["enrolled"]=False;x["receipts"][1]["enrollment_revision"]="old";x["receipts"][2]["recovery_drill_date"]="2026-11-14";x["receipts"].pop(3)
        c,o=run();assert c==1 and o["held"]==4
        assert {f for q in o["review"] for f in q["flags"]}=={"not_enrolled","stale_rollout","missing_or_stale_drill","missing_receipt"}
        print("24 seat/application pairs accepted; unenrolled, stale revision, stale drill and missing receipt each held.")
