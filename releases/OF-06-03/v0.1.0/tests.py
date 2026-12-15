import json,unittest
from pathlib import Path
from learning_roster import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_due_boundary(self):
        self.d["as_of"]="2026-12-20"
        self.assertEqual(audit(self.d)["open_count"],1)
        self.d["as_of"]="2026-12-21"
        self.assertEqual(audit(self.d)["follow_up"][0]["findings"],["overdue"])
    def test_coaching(self):
        self.d["receipts"][0]["coached"]=None
        self.assertEqual(audit(self.d)["follow_up"][0]["findings"],["missing_coaching"])
    def test_input(self):
        self.d["receipts"][0]["coached"]="2026-12-01"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("a",1),("a",2)])
if __name__=="__main__":unittest.main()
