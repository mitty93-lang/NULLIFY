# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return {"policy":"candidate-v3","as_of":"2026-12-14","overrides":[],
            "expected":[dict(test=f"check-{i}",expected="block" if i%2==0 else "permit",allow_override=i==0) for i in range(24)],
            "receipts":[dict(test=f"check-{i}",policy="candidate-v3",observed="block" if i%2==0 else "permit",record=f"saved-{i}") for i in range(24)]}
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"review.json"
        def invoke():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("transfer_gate.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert invoke()[0]==0
        x["receipts"][0]["observed"]="permit"
        x["overrides"]=[dict(test="check-0",policy="candidate-v3",expires="2026-12-15",approval="review-record")]
        assert invoke()[0]==0
        x["receipts"][1]["policy"]="old-v2";x["receipts"].pop(2)
        x["overrides"][0]["expires"]="2026-12-13"
        c,o=invoke();assert c==1 and {r["state"] for r in o["checks"]}=={"pass","mismatch","wrong_policy_version","missing"}
        print("workflow: 24 required decisions and valid override passed; expired override, obsolete receipt and missing test blocked")
