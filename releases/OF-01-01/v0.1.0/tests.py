import json,unittest
from pathlib import Path
from datetime import date
from firmware_assessment import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):
        root=Path(__file__).parent
        self.b=json.loads((root/"baseline.demo.json").read_text())
        self.o=json.loads((root/"observation.demo.json").read_text())
    def test_expiry_boundary(self):
        self.assertTrue(audit(self.b,self.o,date(2026,12,15))["ready"])
        self.assertEqual({r["status"] for r in audit(self.b,self.o,date(2027,1,1))["controls"]},{"baseline_outside_window"})
    def test_authority(self):
        self.o["controls"]["secure_boot"]["source"]=self.b["authority"]
        self.assertEqual(audit(self.b,self.o,date(2026,12,15))["controls"][2]["status"],"nonindependent_source")
    def test_strict(self):
        self.o["controls"]["secure_boot"]["recorded_on"]="2026-12-16"
        with self.assertRaises(ValueError):audit(self.b,self.o,date(2026,12,15))
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
