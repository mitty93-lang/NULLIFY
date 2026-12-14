import hashlib,json,tempfile,subprocess,sys
from pathlib import Path
def plan():
    return {"as_of":"2026-12-14","controls":["disk-policy","update-policy"],
            "endpoints":{f"node-{i}":"pilot" if i<10 else "department" for i in range(40)},
            "results":[dict(endpoint=f"node-{i}",control=c,status="fail" if i==39 and c=="disk-policy" else "pass",
                            evidence=f"receipt-{i}-{c}") for i in range(40) for c in ("disk-policy","update-policy")],
            "exceptions":[dict(endpoint="node-39",control="disk-policy",expires="2026-12-31",approval="approval-39")]}
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"rollout.json"
        x=plan()
        def run():
            p.write_text(json.dumps(x))
            before=hashlib.sha256(p.read_bytes()).digest()
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("baseline_rollout.py")),str(p)],capture_output=True,text=True,timeout=15)
            assert hashlib.sha256(p.read_bytes()).digest()==before
            return r.returncode,json.loads(r.stdout)
        rc,o=run()
        assert rc==0 and o["waves"]["department"]["excepted"]==1
        x["results"].pop(0);x["exceptions"][0]["expires"]="2026-12-13"
        rc,o=run()
        assert rc==1 and o["waves"]["pilot"]["holds"][0]["reason"]=="missing" and o["waves"]["department"]["holds"][0]["reason"]=="expired_exception"
        print("workflow: 40 endpoints across two waves; valid exception accepted; missing result and expired exception blocked")
