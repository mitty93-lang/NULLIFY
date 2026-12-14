import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
def rule(k,g,s,a):return dict(id=k,groups=g,services=s,action=a)
groups=["staff","guest","support"];services=["reporting","archive","help"]
approved={("staff","reporting"),("support","help")}
matrix=dict(groups=groups,services=services,expected=[dict(group=g,service=s,action="allow" if (g,s) in approved else "deny") for g in groups for s in services])
before=dict(rules=[rule("staff-reports",["staff"],["reporting"],"allow")])
good=dict(rules=before["rules"]+[rule("support-help",["support"],["help"],"allow")])
bad=dict(rules=[rule("wrong-change",["staff","guest"],["reporting"],"allow")])
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    def invoke(after):
        paths=[root/x for x in ("before.json","after.json","expected.json")]
        for p,x in zip(paths,(before,after,matrix)):p.write_text(json.dumps(x))
        sums=[hashlib.sha256(p.read_bytes()).digest() for p in paths]
        r=subprocess.run([sys.executable,"-I",str(here/"policy_diff_gate.py"),*map(str,paths)],capture_output=True,text=True,timeout=15)
        assert sums==[hashlib.sha256(p.read_bytes()).digest() for p in paths]
        return r.returncode,json.loads(r.stdout)
    rc,report=invoke(good)
    assert rc==0 and report["cells_reviewed"]==9 and report["mismatches"]==0
    rc,report=invoke(bad)
    assert rc==1 and report["mismatches"]==2
    assert {r["status"] for r in report["changes_and_findings"]}=={"unexpected_allow","unexpected_deny"}
    print("workflow: all nine declared cells passed approved rollout; unsafe rollout rejected (unexpected allow + unexpected deny)")
