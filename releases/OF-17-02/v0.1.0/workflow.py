# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    ids=[f"ticket-{i}" for i in range(16)]
    return dict(approved=[dict(ticket=i,zone="approved-unit",worker="maintenance",operator="site-operator",approver="control-desk",
          opens=1800000200,closes=1800000300,closeout_limit=1800000350) for i in ids],
      observed=[dict(ticket=i,zone="approved-unit",worker="maintenance",operator="site-operator",start=1800000220,end=1800000295,
          closeout=1800000320,receipt="closeout-record") for i in ids])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"review"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("window_ledger.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["observed"][0]["end"]=1800000301;x["observed"][1]["operator"]="not-approved";x["observed"][2]["closeout"]=1800000351
        c,o=run();assert c==1 and o["held"]==3
        assert {z for r in o["rows"] for z in r["flags"]}=={"scope_or_owner_mismatch","outside_approved_window","late_closeout"}
        print("16 scoped sessions accepted; wrong operator, window overrun and late closeout held.")
