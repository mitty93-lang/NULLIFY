import json,unittest
from pathlib import Path
from loss_evidence import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_split(self):
        self.d["receipts"][0]["minor"]-=500
        self.d["receipts"].append(dict(line="a",receipt="X",minor=500))
        self.assertEqual(audit(self.d)["supported_minor"],256000)
    def test_zero(self):
        self.d["lines"][0]["minor"]=0
        self.d["receipts"].pop(0)
        self.assertEqual(audit(self.d)["lines"][0]["findings"],["missing_receipts"])
    def test_invalid(self):
        self.d["receipts"][0]["minor"]=True
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
