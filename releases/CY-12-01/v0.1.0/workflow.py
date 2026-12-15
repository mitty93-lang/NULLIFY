# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    a=[dict(receipt=f"ref-{i}",time=1800000000+i,class_id="admin-expired") for i in range(48)]
    return dict(max_skew_seconds=10,source_a=a,source_b=[dict(r,time=r["time"]+10) for r in reversed(a)])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"batch"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("receipt_join.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and o["matched"]==48
        x["source_b"][0]["time"]+=1;x["source_b"][1]["class_id"]="other";x["source_b"].pop(2)
        c,o=run();assert c==1 and o["matched"]==45 and {s for q in o["findings"] for s in q["flags"]}=={"timestamp_skew","classification_mismatch","missing_source_b"}
        print("48 reordered receipts matched at the inclusive boundary; missing, late and classification conflict each held.")
