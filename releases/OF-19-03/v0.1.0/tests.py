import json,unittest
from pathlib import Path
from service_terms import run,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_union(self):
        self.assertEqual(run(self.d)["services"][0]["recorded_outage_minutes"],75)
        self.d["outages"][0]["start"]="2026-10-14T01:00Z"
        self.assertEqual(run(self.d)["services"][0]["recorded_outage_minutes"],9*1440+11*60+15)
    def test_leap(self):
        self.d.update(start="2024-02-01T00:00Z",end="2024-03-01T00:00Z")
        self.assertEqual(run(self.d)["period_minutes"],41760)
    def test_invalid(self):
        self.d["outages"][1]["end"]=self.d["outages"][1]["start"]
        with self.assertRaises(ValueError):run(self.d)
        with self.assertRaises(ValueError):pairs([("a",1),("a",2)])
if __name__=="__main__":unittest.main()
