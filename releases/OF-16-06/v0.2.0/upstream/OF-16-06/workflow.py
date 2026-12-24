# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    keys=[f"control-{i}" for i in range(16)]
    return dict(as_of="2026-12-15",requirements=[dict(control=k,owner="team-a",max_age_days=15,permits_exception=True) for k in keys],
          evidence=[dict(control=k,date="2026-12-01",status="pass" if i else "fail",reference="evaluation-note") for i,k in enumerate(keys)],
          exceptions=[dict(control=keys[0],approver="review-desk",expires="2026-12-15",reference="approval")])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"assessment"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("covenant_review.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["controls"])==16
        x["exceptions"][0]["expires"]="2026-12-14";x["evidence"][1]["date"]="2026-11-28";x["evidence"].pop(2)
        c,o=run();assert c==1 and o["held"]==3
        assert {r["state"] for r in o["controls"]}=={"failed_control","stale_evidence","missing_evidence","accepted"}
        print("16 requirements reconciled including valid exception; expiry, stale receipt and missing receipt held.")
