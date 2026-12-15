# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    contract={"state":["ready","held"]}
    sources={"alpha":dict(revision="v2",owner="security",fields={"state":dict(input="result",values={"YES":"ready","NO":"held"})}),
             "beta":dict(revision="v1",owner="ops",fields={"state":dict(input="outcome",values={"UP":"ready","DOWN":"held"})})}
    rows=[dict(source="alpha",revision="v2",data={"result":"YES","unused":"do-not-output"}) for _ in range(12)]
    rows += [dict(source="beta",revision="v1",data={"outcome":"UP"}) for _ in range(12)]
    return dict(contract=contract,sources=sources),rows
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x,rows=sample();p,q=[Path(d)/v for v in ("rules","export")]
        def run():
            p.write_text(json.dumps(x));q.write_text(json.dumps(rows))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("event_bridge_map.py")),str(p),str(q)],capture_output=True,text=True,timeout=15)
            assert "do-not-output" not in r.stdout and "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["normalized"])==24
        rows[0]["revision"]="v1";rows[23]["data"]["outcome"]="OTHER"
        c,o=run();assert c==1 and len(o["normalized"])==22 and {r["status"] for r in o["held"]}=={"unknown_source_revision","unmapped_contract_field"}
        print("24 two-source rows normalized; stale revision and unmapped enum held; unrelated field not emitted.")
