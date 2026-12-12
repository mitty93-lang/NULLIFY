import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from pod_gate import gate,CREDIT
ROOT=Path(__file__).parent
def manifest():return json.loads((ROOT/"example.json").read_text())
def spec(d):return d["spec"]["template"]["spec"]
def assess(d):return gate([("fixture",d)])
def findings(d):return {x["rule"] for x in assess(d)["workloads"][0]["findings"]}

class Tests(unittest.TestCase):
    def test_good_deployment(self):self.assertTrue(assess(manifest())["allowed"])
    def test_host_controls(self):
        d=manifest();p=spec(d);p["hostPID"]=True;p["hostNetwork"]=True;p["volumes"]=[{"name":"bad","hostPath":{"path":"/tmp"}}]
        p["containers"][0]["ports"]=[{"containerPort":80,"hostPort":80}]
        self.assertEqual(findings(d),{"host_namespace_disallowed","host_path_disallowed","host_port_disallowed"})
    def test_override_root_or_seccomp(self):
        d=manifest();c=spec(d)["containers"][0]["securityContext"]
        c.update(runAsNonRoot=False,runAsUser=0,seccompProfile={"type":"Unconfined"})
        self.assertEqual(findings(d),{"must_run_as_non_root","uid_must_be_positive","seccomp_runtime_default_required"})
    def test_init_and_ephemeral_checked(self):
        d=manifest();p=spec(d)
        p["initContainers"]=[{"name":"init","securityContext":{"privileged":True}}]
        p["ephemeralContainers"]=[{"name":"debug","securityContext":{"allowPrivilegeEscalation":True,"capabilities":{"add":["SYS_ADMIN"]}}}]
        r=assess(d)["workloads"][0]["findings"]
        self.assertTrue(any("initContainers" in f["path"] for f in r))
        self.assertTrue(any("ephemeralContainers" in f["path"] for f in r))
    def test_cron_job(self):
        p=spec(manifest())
        d={"kind":"CronJob","apiVersion":"batch/v1","metadata":{"name":"nightly"},
           "spec":{"jobTemplate":{"spec":{"template":{"spec":p}}}}}
        self.assertTrue(assess(d)["allowed"])
    def test_lists_and_duplicates(self):
        d=manifest()
        with self.assertRaises(ValueError):assess({"kind":"List","apiVersion":"v1","items":[d,d]})
        self.assertTrue(assess({"kind":"List","apiVersion":"v1","items":[d]})["allowed"])
    def test_unsupported_kind(self):
        with self.assertRaises(ValueError):assess({"kind":"ConfigMap","apiVersion":"v1"})
    def test_unsupported_windows(self):
        d=manifest();spec(d)["os"]={"name":"windows"}
        with self.assertRaises(ValueError):assess(d)
    def test_invalid_empty_containers(self):
        d=manifest();spec(d)["containers"]=[]
        with self.assertRaises(ValueError):assess(d)
    def test_cli_allows(self):
        r=subprocess.run([sys.executable,str(ROOT/"pod_gate.py"),str(ROOT/"example.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(r.stderr.strip(),CREDIT)
        self.assertEqual(json.loads(r.stdout)["findings"],0)
    def test_cli_blocks(self):
        with tempfile.TemporaryDirectory() as t:
            d=manifest();spec(d)["hostIPC"]=True
            path=Path(t,"violation.json");path.write_text(json.dumps(d),encoding="utf-8")
            r=subprocess.run([sys.executable,str(ROOT/"pod_gate.py"),str(path)],capture_output=True,text=True)
            self.assertEqual(r.returncode,1)
            self.assertFalse(json.loads(r.stdout)["allowed"])
