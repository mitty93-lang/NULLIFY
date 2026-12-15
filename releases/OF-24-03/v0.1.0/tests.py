import json,unittest
from pathlib import Path
from custody_approval import audit,pairs
class Tests(unittest.TestCase):
    def setUp(self):self.d=json.loads(Path(__file__).with_name("example.json").read_text())
    def test_missing(self):
        self.d["drills"][0]["votes"].pop()
        self.assertEqual(audit(self.d)["results"][0]["findings"],["missing:observer"])
    def test_reused(self):
        self.d["drills"][0]["votes"][0]["actor"]="quality"
        self.assertEqual(audit(self.d)["results"][0]["findings"],["wrong_actor_role:supervision","reused_actor:supervision"])
    def test_invalid(self):
        self.d["drills"][0]["votes"][0]["approved"]=1
        with self.assertRaises(ValueError):audit(self.d)
        with self.assertRaises(ValueError):pairs([("x",1),("x",2)])
if __name__=="__main__":unittest.main()
