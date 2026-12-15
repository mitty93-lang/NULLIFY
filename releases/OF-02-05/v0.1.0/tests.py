import json,unittest
from pathlib import Path
from fleet_evidence import checked,pairs
class Tests(unittest.TestCase):
    def setUp(self): self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_exact_limit(self):
        self.assertEqual(checked(self.d)["counts"],dict(pass_count=1,excepted_count=1,action_count=0))
        self.d["evidence"][0]["checked_on"]="2026-12-07"
        self.assertEqual(checked(self.d)["results"][1]["status"],"stale")
    def test_exception_cannot_hide_missing(self):
        self.d["evidence"].pop()
        self.assertEqual(checked(self.d)["results"][0]["status"],"missing")
    def test_strict(self):
        self.d["evidence"][0]["checked_on"]="2026-12-16"
        with self.assertRaises(ValueError):checked(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
