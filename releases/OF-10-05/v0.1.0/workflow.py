# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    values=[dict(scope="org-"+str(i//3),control="check-"+str(i%3),value=bool(i%2)) for i in range(60)]
    return dict(policy=[dict(x,owner="assurance") for x in values],baseline=[dict(x) for x in values],candidate=[dict(x) for x in values])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"register.json"; x=sample()
        def run():
            path.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("posture_rollup.py")),str(path)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            o=json.loads(r.stdout)
            assert all("value" not in row for row in o["observations"])
            return r.returncode,o
        assert run()[0]==0
        x["candidate"][0]["value"]=not x["candidate"][0]["value"]
        x["baseline"][1]["value"]=not x["baseline"][1]["value"]
        x["candidate"].pop(2)
        rc,o=run()
        assert rc==1 and {r["status"] for r in o["owner_queue"]}=={"new_drift","missing"}
        assert sum(r["status"]=="recovered" for r in o["observations"])==1
        print("workflow: 60 clean controls pass; new drift and missing evidence queued, repair distinguished")
