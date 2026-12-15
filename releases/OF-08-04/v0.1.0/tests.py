import json,unittest
from pathlib import Path
from signoff_matrix import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_waiver(self):
        self.assertTrue(audit(self.d)["ready"])
        self.d["waivers"][0]["approver"]="team-review"
        self.assertEqual(audit(self.d)["gates"][0]["status"],"waiver_not_independent")
    def test_stale_and_expired(self):
        self.d["requirements"][1]["max_age_days"]=4
        self.d["as_of"]="2026-12-17"
        self.assertEqual([x["status"] for x in audit(self.d)["gates"]],["waiver_not_effective","stale"])
    def test_invalid(self):
        self.d["receipts"][0]["date"]="2026-12-16"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
