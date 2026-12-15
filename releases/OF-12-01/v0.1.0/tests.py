import copy,json,unittest
from pathlib import Path
from parser_continuity import continuity,object_pairs

class Tests(unittest.TestCase):
    def setUp(self):
        self.base=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_inclusive(self):
        self.assertEqual(continuity(self.base)["healthy"],["archive-gateway","office-audit"])
        self.base["receipt"][0]["observed_at"]="2026-12-15T10:44:59Z"
        self.assertEqual(continuity(self.base)["findings"][0]["findings"],["stale_receipt"])
    def test_silent_and_extra(self):
        new=copy.deepcopy(self.base["receipt"][1])
        new["source"]="unregistered"
        self.base["receipt"].append(new)
        self.base["receipt"][1].update(seen=0,parsed=0)
        self.assertEqual(continuity(self.base)["findings"],[{"source":"office-audit","findings":["no_traffic_observed"]},{"source":"unregistered","findings":["unregistered_source"]}])
    def test_invalid(self):
        self.base["receipt"][0]["seen"]=True
        with self.assertRaises(ValueError):continuity(self.base)
        with self.assertRaises(ValueError):object_pairs([("source","one"),("source","two")])

if __name__=="__main__":unittest.main()
