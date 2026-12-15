import json,unittest
from pathlib import Path
from checkout_scripts import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_expiry(self):
        self.assertFalse(audit(self.d)["review_needed"])
        self.d["as_of"]="2026-12-16"
        self.assertEqual(audit(self.d)["counts"]["expired_approval"],1)
    def test_exact(self):
        self.d["observed"][0]["digest"]="d"*64
        self.assertEqual(audit(self.d)["counts"]["unapproved_change"],1)
    def test_invalid(self):
        self.d["approvals"][0]["previous"]="d"*64
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
