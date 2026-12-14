# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    a=[f"device-{i}" for i in range(24)]
    x=dict(plan=[dict(item=k,original="v1",target="v2",window_start=1797000000,window_end=1797000300,rollback_deadline=1797000600) for k in a],
        outcomes=[dict(item=k,completed=1797000190,observed="v2",postcheck="pass",rollback_at=None,rollback_version=None,rollback_postcheck=None) for k in a])
    x["outcomes"][0].update(postcheck="fail",rollback_at=1797000500,rollback_version="v1",rollback_postcheck="pass")
    return x
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"batch.json";x=sample()
        def run():
            p.write_text(json.dumps(x))
            q=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("patch_closeout.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in q.stderr
            return q.returncode,json.loads(q.stdout)
        rc,o=run();assert rc==0 and o["outcomes"][0]["state"]=="rollback_verified"
        x["outcomes"][0]["rollback_at"]=1797000601;x["outcomes"][1]["completed"]=1797000301;x["outcomes"][2]["observed"]="v3"
        rc,o=run();assert rc==1 and o["held"]==3
        print("workflow: 24 approved window outcomes accepted; late rollback, window overrun and wrong target held")
