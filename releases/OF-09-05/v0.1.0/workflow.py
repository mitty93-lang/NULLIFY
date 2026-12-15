# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def sample():
    zones=["build","review"]
    return dict(policy=[dict(pool=z,allowed_zone=z) for z in zones],
       registries=[dict(registry=z,zone=z,immutable=True) for z in zones],
       runners=[dict(runner=f"r-{z}-{n}",pool=z,registry=z,ephemeral=True,identity_scoped=True) for z in zones for n in range(7)])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        x=sample();p=Path(d)/"review"
        def run():
            p.write_text(json.dumps(x))
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("runner_boundary.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)
        c,o=run();assert c==0 and len(o["runners"])==14
        x["runners"][0]["registry"]="review";x["runners"][1]["ephemeral"]=False;x["runners"][2]["identity_scoped"]=False
        c,o=run();assert c==1 and o["held"]==3
        assert {f for r in o["runners"] for f in r["flags"]}=={"registry_zone_mismatch","persistent_runner","identity_scope_missing"}
        print("14 approved assignments passed; cross-zone registry, persistent runner and unscoped identity held.")
