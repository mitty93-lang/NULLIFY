# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return dict(revision="rollout-1",rules={"serviced":"allow","intake":"quarantine"},
        approved=[dict(device=f"unit-{i}",class_id="serviced" if i%2 else "intake") for i in range(36)],
        receipts=[dict(device=f"unit-{i}",revision="rollout-1",action="allow" if i%2 else "quarantine",record="receipt") for i in range(36)])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"rollout.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("class_admission.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["receipts"][0]["action"]="allow";x["receipts"][1]["revision"]="older";x["receipts"].pop(2)
        c,o=run();assert c==1 and o["holds"]==3
        assert {q["state"] for q in o["inventory_results"]}=={"verified","decision_mismatch","stale_policy","missing_evidence"}
        print("workflow: 36 correct admissions held clear; bad quarantine, stale policy and missing evidence held")
