# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from transition_lane import evaluate
from workflow import sample
class Test(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["components"].append(x["components"][0])
  with self.assertRaises(ValueError):evaluate(x)
 def test_missing(self):
  x=sample();x["components"][2]["requires"]=["absent"]
  self.assertEqual(evaluate(x)["blocked"],1)
 def test_current(self):
  x=sample();x["components"][0]["observed"]=x["desired"];x["components"][0]["wave"]=900
  self.assertEqual(evaluate(x)["blocked"],0)
if __name__=="__main__":unittest.main()
