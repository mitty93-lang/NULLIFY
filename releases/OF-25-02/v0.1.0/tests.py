import json,unittest
from pathlib import Path
from procurement_gate import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_boundary(self):
        self.d["requirements"][0]["max_age_days"]=5
        self.assertEqual(audit(self.d)["blocked"],0)
        self.d["requirements"][0]["max_age_days"]=4
        self.assertEqual(audit(self.d)["results"][0]["findings"],["stale_submission"])
    def test_nonaccepting_review(self):
        self.d["acceptance"][0].update(date="2026-12-09",decision="deferred")
        self.assertEqual(audit(self.d)["results"][0]["findings"],["review_before_submission","review_deferred"])
    def test_invalid(self):
        self.d["supplier"][0]["control"]="unknown"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
