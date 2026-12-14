import copy
import json
from pathlib import Path
import subprocess,sys,tempfile,unittest

HERE=Path(__file__).resolve().parent
EX=json.loads((HERE/"example.json").read_text(encoding="utf-8"))

class Cli(unittest.TestCase):
    def setUp(self):
        self.ex=copy.deepcopy(EX)
    def run_cli(self):
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/"in.json"
            f.write_text(json.dumps(self.ex),encoding="utf-8")
            r=subprocess.run([sys.executable,str(HERE/"merge_road.py"),str(f)],text=True,capture_output=True,timeout=20)
        return r,json.loads(r.stdout) if r.stdout else None
    def test_dependencies(self):
        r,o=self.run_cli()
        self.assertEqual(r.returncode,0,r.stderr)
        rows={x["id"]:x for x in o["roadmap"]}
        self.assertEqual(rows["retire"]["start_day"],rows["verify"]["finish_day_exclusive"])
        self.assertEqual(o["finish_boundary"],8)
    def test_bridge_late(self):
        self.ex["milestones"][-1]["deadline"]=6
        r,o=self.run_cli()
        self.assertEqual(r.returncode,1)
        self.assertEqual(o["late_by_owner"],{"integration":1})
    def test_capacity(self):
        self.ex["owners"]["security"]=2
        r,o=self.run_cli()
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(o["finish_boundary"],6)
    def test_cycle(self):
        self.ex["milestones"][0]["predecessors"]=["retire"]
        r,o=self.run_cli()
        self.assertEqual(r.returncode,2)
        self.assertIn("cycle",r.stderr)
        self.assertIsNone(o)
    def test_unknown_owner(self):
        self.ex["milestones"][0]["owner"]="ghost"
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_unknown_dependency(self):
        self.ex["milestones"][0]["predecessors"]=["ghost"]
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_duplicate_milestone(self):
        self.ex["milestones"].append(self.ex["milestones"][0])
        self.assertEqual(self.run_cli()[0].returncode,2)
    def test_stable_roadmap(self):
        _,a=self.run_cli()
        self.ex["milestones"].reverse()
        _,b=self.run_cli()
        self.assertEqual(a["roadmap"],b["roadmap"])
        self.assertNotEqual(a["input_sha256"],b["input_sha256"])
    def test_scale(self):
        self.ex["milestones"]=[dict(id="m"+str(i),owner="security",days=1,deadline=5000,
                                    predecessors=["m"+str(i-1)] if i else []) for i in range(4000)]
        r,o=self.run_cli()
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(o["finish_boundary"],4000)

if __name__=="__main__":
    unittest.main()
