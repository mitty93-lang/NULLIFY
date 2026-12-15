# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    rows=[(f"team-{i}",c,a) for i in range(4) for c,a in (("office","allow"),("unknown","isolate"),("disallowed","block"))]
    return dict(revision="proposed",requirements=[dict(cohort=g,category=c,action=a,minimum_samples=10) for g,c,a in rows],
        receipts=[dict(cohort=g,category=c,revision="proposed",counts={p:10 if p==a else 0 for p in ("allow","isolate","block")}) for g,c,a in rows])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"batch.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("browser_disposition.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and sum(q["samples"] for q in o["review"])==120
        x["receipts"][1]["counts"]["allow"]=1;x["receipts"][2]["revision"]="old";x["receipts"].pop(3)
        c,o=run();assert c==1 and o["held"]==3
        print("workflow: 120 qualifying receipts passed; isolation mismatch, stale revision and missing scope held")
