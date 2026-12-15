import json,unittest
from pathlib import Path
from browser_wave import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_due(self):
        self.d["as_of"]="2026-12-22"
        self.assertEqual(audit(self.d)["devices"][2]["status"],"pending")
        self.d["as_of"]="2026-12-23"
        self.assertEqual(audit(self.d)["devices"][2]["finding"],"missing_install")
    def test_wrong_way(self):
        self.d["exceptions"][0]["to_revision"]="rev4"
        self.assertEqual(audit(self.d)["devices"][1]["finding"],"wrong_revision")
    def test_strict(self):
        self.d["inventory"][0]["installed"]=0
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
