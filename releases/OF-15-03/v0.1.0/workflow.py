# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    boxes=[f"box-{i}" for i in range(12)]
    return dict(case="mock-response",mailboxes=boxes,events=[dict(mailbox=b,phase=p,second=1797000000+i,receipt=f"ref-{b}-{i}") for b in boxes for i,p in enumerate(("identified","contained","reviewed","restore_verified"))])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"case.json";x=sample()
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("mail_case_replay.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["events"][5]["second"]=1797000000;x["events"].pop(1)
        c,o=run();assert c==1 and o["unresolved"]==2
        assert {q["status"] for b in o["mailboxes"] for q in b["timeline"]}=={"verified","missing","prerequisite_unmet","out_of_order"}
        print("workflow: 12 complete response timelines accepted; missing containment and out-of-order handoff rejected")
