import json,unittest
from pathlib import Path
from policy_pulse import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_window(self):
        self.assertEqual(audit(self.d)["policies"][1]["exception"],1)
        self.d["events"][0]["date"]="2026-12-08"
        self.assertEqual(audit(self.d)["excluded_events"],1)
    def test_owner(self):
        self.d["events"][1]["handoff"]="other"
        self.assertEqual(audit(self.d)["policies"][0]["handoffs"],[dict(event="e2",finding="wrong_team")])
    def test_invalid(self):
        self.d["events"][1]["date"]="2026-12-16"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
