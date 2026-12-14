import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path

HOME=Path(__file__).resolve().parent
BASE=json.loads((HOME/"example.json").read_text(encoding="utf-8"))

class CLI(unittest.TestCase):
    def setUp(self):
        self.doc=copy.deepcopy(BASE)
    def go(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"roster.json"
            f.write_text(json.dumps(self.doc),encoding="utf-8")
            p=subprocess.run([sys.executable,str(HOME/"surge_window.py"),str(f)],text=True,capture_output=True,timeout=20)
        return p,json.loads(p.stdout) if p.stdout else {}
    def test_gaps(self):
        p,o=self.go()
        self.assertEqual(p.returncode,1,p.stderr)
        self.assertEqual(o["roles"][0]["understaffed_minutes"],120)
        self.assertEqual(o["roles"][0]["gaps"][0]["available"],1)
        self.assertNotIn("staff-value",p.stdout)
    def test_slow_excluded(self):
        _,o=self.go()
        self.assertEqual(o["roles"][0]["slow_windows_excluded"],1)
    def test_exact_activation_limit(self):
        self.doc["windows"][-1]["activation_minutes"]=30
        p,o=self.go()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertFalse(o["has_gap"])
    def test_no_double_count(self):
        self.doc["windows"].append(dict(self.doc["windows"][0],start="2026-12-01T01:00Z"))
        _,o=self.go()
        self.assertEqual(o["roles"][0]["understaffed_minutes"],120)
    def test_reject_cross_role(self):
        self.doc["minimums"].append(dict(role="coordinator",minimum=1,activation_limit_minutes=30))
        self.doc["windows"].append(dict(self.doc["windows"][0],role="coordinator"))
        self.assertEqual(self.go()[0].returncode,2)
    def test_reject_duplicate(self):
        self.doc["windows"].append(self.doc["windows"][0])
        self.assertEqual(self.go()[0].returncode,2)
    def test_clipped_outside(self):
        self.doc["windows"].append(dict(self.doc["windows"][0],start="2026-11-30T00:00Z",end="2026-11-30T05:00Z"))
        self.assertEqual(self.go()[1]["overlapping_windows_examined"],3)
    def test_boundary_handoff(self):
        self.doc["minimums"][0]["minimum"]=1
        self.doc["windows"]=[dict(self.doc["windows"][0],end="2026-12-01T02:00Z"),self.doc["windows"][1]]
        self.assertEqual(self.go()[1]["roles"][0]["gaps"],[])
    def test_scale(self):
        self.doc["windows"]=[dict(self.doc["windows"][0],person="staff-value-"+str(i)) for i in range(7000)]
        p,o=self.go()
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(o["overlapping_windows_examined"],7000)

if __name__=="__main__":
    unittest.main()
