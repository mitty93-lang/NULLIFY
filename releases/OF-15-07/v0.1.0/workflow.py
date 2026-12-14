# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return {"stages":[dict(stage=k,primary="primary",fallback="backup",primary_window=30,fallback_window=20) for k in ("intake","triage","review")],
            "receipts":[dict(stage="intake",actor="primary",second=10),dict(stage="triage",actor="backup",second=45),dict(stage="review",actor="primary",second=60)]}
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"drill.json"
        def run():
            p.write_text(json.dumps(x))
            proc=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("escalation_clock.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in proc.stderr
            return proc.returncode,json.loads(proc.stdout)
        c,o=run();assert c==0 and o["stages"][1]["status"]=="fallback_accepted"
        x["receipts"][1]["second"]=61
        c,o=run();assert c==1 and o["stages"][1]["status"]=="no_timely_acknowledgement" and o["stages"][2]["status"]=="blocked_by_prior_stage"
        print("workflow: three-stage fallback drill passed; late fallback held downstream response")
