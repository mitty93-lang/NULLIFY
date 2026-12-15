import json,unittest
from pathlib import Path
from owner_concord import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_same_owner_duplicate(self):
        x=self.d["sources"][0]["assets"];x.append(x[0])
        self.assertEqual(audit(self.d)["findings"][0]["duplicate_sources"],["inventory"])
    def test_all_blank(self):
        for s in self.d["sources"]:s["assets"][0]["owner"]=None
        self.assertEqual(audit(self.d)["findings"][0]["blank_owner_sources"],["custody","inventory"])
    def test_invalid(self):
        self.d["sources"][1]["assets"]=0
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("a",1),("a",2)])
if __name__=="__main__":unittest.main()
