import json,unittest
from pathlib import Path
from model_decision import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_expiry(self):
        self.d["as_of"]="2026-12-31"
        self.assertEqual(audit(self.d)["blocked"],0)
        self.d["as_of"]="2027-01-01"
        self.assertEqual(audit(self.d)["models"][0]["checks"][0]["findings"],["expired"])
    def test_wrong_revision_and_pending(self):
        self.d["evidence"][0].update(revision="r2",result="pending")
        self.assertEqual(audit(self.d)["models"][0]["checks"][0]["findings"],["wrong_revision","pending"])
    def test_invalid(self):
        self.d["models"][0]["checks"].append("evaluation")
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
