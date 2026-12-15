# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    tickets=[f"work-{i}" for i in range(18)]
    return dict(as_of="2026-12-15",obligations=[dict(ticket=k,component=k,required="v3",due="2026-12-14",owner="build-team") for k in tickets],
                inventory=[dict(component=k,installed="v3" if i else "v2") for i,k in enumerate(tickets)],
                exceptions=[dict(ticket="work-0",observed="v2",expires="2026-12-15",approver="review-desk",receipt="approval")])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"review"
        def run():
            p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("patch_queue.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["obligations"])==18
        x["exceptions"][0]["expires"]="2026-12-14";x["inventory"].pop(1);x["inventory"][1]["installed"]="v1";x["obligations"][2]["due"]="2026-12-15"
        c,o=run();assert c==1 and o["held"]==3
        assert {r["state"] for r in o["obligations"]}=={"done","overdue","inventory_missing","pending"}
        print("18 obligations cleared with a valid exception; expired exception, absent inventory and due-today work held.")
