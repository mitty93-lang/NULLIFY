# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    k="pod-security.kubernetes.io/enforce"
    p={f"ns-{i}":{"level":"restricted","version":"v1.32"} for i in range(20)}
    s={"kind":"List","items":[{"kind":"Namespace","metadata":{"name":n,"labels":{k:"restricted",k+"-version":"v1.32"}}} for n in p]}
    return p,s
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        a,b=[Path(d)/q for q in ("policy","snapshot")];p,s=sample()
        def run():
            a.write_text(json.dumps(p));b.write_text(json.dumps(s))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("namespace_baseline.py")),str(a),str(b)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        assert run()[0]==0
        s["items"][0]["metadata"]["labels"].clear()
        s["items"][1]["metadata"]["labels"]["pod-security.kubernetes.io/enforce"]="baseline"
        s["items"].pop(2)
        rc,o=run()
        assert rc==1 and o["held"]==3 and {r["state"] for r in o["scoped"]}=={"matches","missing_enforcement_label","does_not_match","missing_namespace"}
        print("20 approved namespaces passed; missing label, weaker setting, and absent namespace held")
