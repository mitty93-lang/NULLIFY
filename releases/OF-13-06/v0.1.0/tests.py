import json,unittest
from pathlib import Path
from closeout_queue import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_due(self):
        self.d["as_of"]="2026-12-20"
        self.assertEqual(audit(self.d)["actionable"],0)
        self.d["as_of"]="2026-12-21"
        self.assertEqual(audit(self.d)["tickets"][1]["findings"],["open_overdue"])
    def test_absent(self):
        self.d["checks"]=[]
        self.assertEqual(audit(self.d)["tickets"][0]["findings"],["closure_without_check"])
    def test_invalid(self):
        self.d["checks"][0]["id"]="unknown"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
