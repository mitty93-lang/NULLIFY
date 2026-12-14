# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    evidence=[dict(name=f"fixture-{i}",version="v1",source="audited-mirror",
                   digest=hashlib.sha256(f"benign fixture {i}".encode()).hexdigest()) for i in range(32)]
    return dict(as_of="2026-12-14",approved=[dict(r,owner="release-review") for r in evidence],evidence=evidence,mitigations=[])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"plan.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("dep_origin.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["evidence"][0]["source"]="different-mirror";x["evidence"].pop(1)
        x["evidence"][1]["digest"]="0"*64
        c,o=run()
        assert c==1 and {"source_mismatch","missing_dependency","pin_mismatch"}<={r["status"] for r in o["checks"]}
        print("workflow: 32 consistent pins accepted; changed origin, missing evidence and SHA-256 mismatch held")
