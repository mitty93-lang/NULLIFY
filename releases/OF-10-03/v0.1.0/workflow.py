# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return dict(required={"event-logging":True,"public-sharing":False},
                zones=[dict(zone="org",parent=None,enabled=False,controls={"event-logging":True,"public-sharing":False}),
                       dict(zone="pilot",parent="org",enabled=True,controls={}),
                       dict(zone="department",parent="pilot",enabled=True,controls={})])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"export"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("guardrail_tree.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["rows"])==4 and {r["origin"] for r in o["rows"]}=={"org"}
        x["zones"][0]["controls"].pop("public-sharing");x["zones"][1]["controls"]["event-logging"]=False
        c,o=run();assert c==1 and o["held"]==4
        assert {q["origin"] for q in o["rows"] if q["status"]=="mismatch"}=={"pilot"}
        print("Two enabled zones inherited both approved controls; removed setting and harmful override held with origin.")
