# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return dict(required=[dict(database="ledger",action=a,minimum=8) for a in ("read","write")],exports=[
        *[dict(format="admin-v1",database="ledger",action="read",receipt=f"ref-read-{i}") for i in range(8)],
        *[dict(format="normalized-v2",scope="ledger",code="W",event_id=f"ref-write-{i}") for i in range(8)]])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"export.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("audit_shape.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr and "ref-read" not in r.stdout
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["exports"].pop();x["exports"].append(dict(x["exports"][0]))
        c,o=run();assert c==1 and o["duplicates"]==1 and sum(not r["met"] for r in o["coverage"])==1
        print("workflow: two real input schemas normalized; 16 accepted metadata records; duplicate and coverage loss held")
