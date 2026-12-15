import json,unittest
from pathlib import Path
from coverage_clock import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_touch_and_overlap(self):
        self.assertEqual(audit(self.d)["promised_minutes"],600)
        self.d["promises"].append(dict(lane="primary",weekday=0,start=700,end=1110))
        r=audit(self.d)
        self.assertEqual((r["promised_minutes"],r["unverified_minutes"]),(630,30))
    def test_last_minute(self):
        self.d["promises"]=[dict(lane="primary",weekday=0,start=1439,end=1440)]
        self.assertEqual(audit(self.d)["gaps"],[dict(lane="primary",weekday=0,start=1439,end=1440)])
    def test_strict(self):
        self.d["drills"][0]["team"]="unknown"
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("a",1),("a",2)])
if __name__=="__main__":unittest.main()
