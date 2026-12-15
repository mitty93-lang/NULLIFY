import json,unittest
from pathlib import Path
from appeal_docket import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_exact_deadline(self):
        self.d["cases"][0]["review"]["date"]="2026-12-12"
        self.assertEqual(audit(self.d)["needs_review"],0)
        self.d["cases"][0]["review"]["date"]="2026-12-13"
        self.assertEqual(audit(self.d)["cases"][0]["findings"],["late_review"])
    def test_without_appeal(self):
        self.d["cases"][1]["appealed"]=None
        self.assertEqual(audit(self.d)["cases"][1]["state"],"no_appeal")
        self.d["cases"][0]["appealed"]=None
        with self.assertRaises(ValueError):audit(self.d)
    def test_strict(self):
        self.d["cases"][0]["review"]["date"]="2026-12-04"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
