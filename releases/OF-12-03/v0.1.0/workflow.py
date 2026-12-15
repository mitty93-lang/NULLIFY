# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return dict(baseline="v1",proposal="v2",minimum_precision_bp=9000,minimum_recall_bp=9000,max_lost=0,
                cases=[dict(id=f"case-{i}",expected=i<20,old=i<20,proposed=i<20) for i in range(40)])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"evidence.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("score_guard.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        for i in (0,1,2):x["cases"][i]["proposed"]=False
        for i in (20,21,22):x["cases"][i]["proposed"]=True
        c,o=run();assert c==1 and o["previous_positives_lost"]==3 and set(o["holds"])=={"precision","recall","paired_regression"}
        print("40 paired observations: reference passes; reduced recall, precision and three lost positives block.")
