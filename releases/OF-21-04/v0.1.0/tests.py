import json,unittest
from pathlib import Path
from drill_scorecard import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_mandatory(self):
        self.d["assessments"][0]["passed"]=False
        r=audit(self.d)["participants"][0]
        self.assertEqual((r["passed_weight"],r["total_weight"],r["status"]),(3,4,"needs_coaching"))
    def test_missing(self):
        self.d["assessments"].pop(0)
        self.assertEqual(audit(self.d)["participants"][0]["status"],"incomplete")
    def test_invalid(self):
        self.d["assessments"][0]["skill"]="unknown"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
