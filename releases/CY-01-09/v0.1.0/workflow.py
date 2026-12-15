# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    lots=[dict(lot="incoming",parent=None,part="component",quantity=100,receipt="incoming-note")]
    lots.extend(dict(lot=f"split-{i}",parent="incoming",part="component",quantity=10,receipt=f"warehouse-ref-{i}") for i in range(10))
    return dict(authorized_roots=["incoming"],lots=lots)
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"records"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("lot_handoff.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["lots"])==11
        x["lots"][-1].update(quantity=11,part="unexpected")
        c,o=run();assert c==1 and o["held"]==11
        tags={i for q in o["lots"] for i in q["holds"]}
        assert tags=={"split_exceeds_parent_quantity","parent_held","part_mismatch"}
        print("100-unit lot split across ten receipts reconciled; oversplit and substituted part held across the chain.")
