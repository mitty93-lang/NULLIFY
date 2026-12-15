import json,unittest
from pathlib import Path
from update_window import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_deadline(self):
        self.d["updates"][0]["at"]="2026-12-15T10:00Z"
        self.d["as_of"]="2026-12-15T13:00Z"
        self.assertEqual(audit(self.d)["needs_review"],0)
        self.d["as_of"]="2026-12-15T13:01Z"
        self.assertEqual(audit(self.d)["results"][1]["state"],"missed")
    def test_chronology(self):
        self.d["approvals"][0]["at"]="2026-12-15T11:00Z"
        self.d["approvals"][0]["approver"]="wrong"
        self.assertEqual(audit(self.d)["results"][0]["findings"],["wrong_approver","approval_after_update"])
    def test_input(self):
        self.d["updates"][0]["at"]="2026-12-15T12:01Z"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
