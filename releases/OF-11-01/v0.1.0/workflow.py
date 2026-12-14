# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    return dict(classes=["plain","internal","restricted"],tags={"public":"plain","workflow":"internal","sensitive":"restricted"},
                inventory=[dict(dataset=f"demo-{i//8}",column=f"col-{i}",tags=["workflow","sensitive"],declared="restricted",owner="data-steward") for i in range(40)])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"inventory.json"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("schema_custody.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        x["inventory"][0]["declared"]="internal";x["inventory"][1]["owner"]=None;x["inventory"][2]["tags"]=["unknown"]
        rc,o=run()
        assert rc==1 and o["held"]==3 and {s for row in o["columns"] for s in row["holds"]}=={"classification_below_required","missing_sensitive_owner","tag_coverage_incomplete"}
        print("workflow: 40 conforming columns passed; downgrade, missing owner and unknown tag blocked")
