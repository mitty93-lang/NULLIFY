import json,unittest
from pathlib import Path
from mitigation_receipt import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_boundary(self):
        self.d["cases"][0]["mitigated"]="2026-12-15T11:30Z"
        self.assertFalse(audit(self.d)["review_needed"])
        self.d["cases"][0]["mitigated"]="2026-12-15T11:31Z"
        self.assertEqual(audit(self.d)["cases"][0]["findings"],["mitigation_late"])
    def test_pending(self):
        self.assertEqual(audit(self.d)["cases"][1]["status"]["acknowledgment"],"pending")
        self.d["as_of"]="2026-12-15T12:06Z"
        self.assertEqual(audit(self.d)["cases"][1]["findings"],["acknowledgment_overdue"])
    def test_invalid(self):
        self.d["cases"][0]["acknowledged"]=None
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
