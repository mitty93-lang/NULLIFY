# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    ids=[f"unit-{i}" for i in range(36)]
    return dict(inventory=[dict(device=k,cohort="pilot",required_update="stable") for k in ids],
                enrollment=[dict(device=k,identity="eid-"+k,receipt="enroll-"+k) for k in ids],
                updates=[dict(device=k,applied_update="stable",receipt="update-"+k) for k in ids])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"roster.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("capsule_roster.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr and "eid-unit" not in r.stdout
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["enrollment"][1]["identity"]=x["enrollment"][0]["identity"]
        x["updates"][3]["applied_update"]="obsolete";x["updates"].pop(4)
        c,o=run();assert c==1 and sum(bool(r["holds"]) for r in o["devices"])==4
        print("workflow: 36 approved devices passed; identity collision, obsolete policy and missing update held four devices")
