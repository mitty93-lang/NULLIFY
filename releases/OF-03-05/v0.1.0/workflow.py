# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def example():
    k={"cohort":"branch","category":"restricted"}
    return dict(as_of="2026-12-14",rules=[dict(k,owner="ops",max_drop_bp=100,minimum_requests=100)],
                baseline=[dict(k,requests=1000,blocked=120)],current=[dict(k,requests=1000,blocked=110)],exceptions=[])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"review.json";x=example()
        def run():
            path.write_text(json.dumps(x))
            p=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("filter_drift.py")),str(path)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in p.stderr
            return p.returncode,json.loads(p.stdout)
        assert run()[0]==0
        x["current"][0]["blocked"]=10
        x["exceptions"]=[dict(cohort="branch",category="restricted",expires="2026-12-13",approval="example-approval")]
        c,o=run();assert c==1 and o["findings"][0]["state"]=="exception_expired"
        x["current"]=[];assert run()[1]["findings"][0]["state"]=="missing_counts"
        print("workflow: 100-bp tolerance accepted; 1100-bp drop and expired exception rejected; missing evidence held")
