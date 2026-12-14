# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def example():
    return dict(start="2026-12-14T06:00:00Z",end="2026-12-14T07:00:00Z",bucket_seconds=300,
                required={"edge":2,"archive":2},
                events=[dict(source=s,id=f"r-{i}-{j}",time=f"2026-12-14T06:{i*5:02d}:{j:02d}Z")
                        for s in ("edge","archive") for i in range(12) for j in (1,2)])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"receipt.json";x=example()
        def invoke():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("feed_accept.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            assert "r-0-1" not in r.stdout
            return r.returncode,json.loads(r.stdout)
        assert invoke()[0]==0
        x["events"].pop(24);x["events"].append(dict(x["events"][0]))
        c,o=invoke()
        assert c==1 and o["duplicate_records"]==1 and o["sources"][0]["deficits"]==[{"start_offset_seconds":0,"observed":1}]
        print("workflow: 48 receipts passed cross-source onboarding; missing bucket evidence and repeated receipt rejected")
