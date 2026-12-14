# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return {"desired":"approved-profile","components":[dict(id="interface-"+str(i),owner="service-owner",
           observed="existing-profile",planned="approved-profile",wave=i,requires=["interface-"+str(i-1)] if i else [])
           for i in range(24)]}
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"inventory.json"; x=sample()
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("transition_lane.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["components"][2]["wave"]=1
        x["components"][4]["planned"]="unapproved"
        c,o=run()
        assert c==1 and o["blocked"]==3
        print("workflow: 24-component approved sequence accepted; invalid wave and uncovered profile blocked three components")
