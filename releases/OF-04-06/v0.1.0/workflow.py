import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    k=[f"grant-{i}" for i in range(20)]
    return dict(as_of="2026-12-14",scope=[dict(grant=g,subject="staff",reviewer="audit") for g in k],
                decisions=[dict(grant=g,reviewer="audit",choice="keep",expires="2026-12-31",evidence="ref") for g in k])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"review.json"
        def run():
            p.write_text(json.dumps(x));r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("review_closure.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["decisions"][0]["expires"]="2026-12-13";x["decisions"][1]["reviewer"]="other";x["decisions"][2]["evidence"]=None
        c,o=run();assert c==1 and o["held"]==3
        print("workflow: 20 reviewed grants closed; stale, wrong-reviewer and missing-evidence decisions held")
