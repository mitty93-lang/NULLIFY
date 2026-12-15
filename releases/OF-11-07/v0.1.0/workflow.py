# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return dict(limit_days=30,stores={"intake":7,"quality":2,"analytics":13,"backup":10},
       flows=[["intake","quality"],["intake","analytics"],["quality","backup"],["analytics","backup"]])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"flows.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("retention_transit.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0
        x["stores"]["backup"]=15
        c,o=run();assert c==1 and o["over_limit"]==1
        row=next(r for r in o["stores"] if r["store"]=="backup")
        assert row["max_age_days"]==35 and row["worst_parent"]=="analytics" and row["excess_days"]==5
        print("workflow: 30-day branching lifecycle clears; 35-day backup path rejected with exact predecessor")
