# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from score_guard import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_missing_negative(self):
  x=sample();x["cases"]=x["cases"][:20]
  with self.assertRaises(ValueError):review(x)
 def test_duplicate(self):
  x=sample();x["cases"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_abstention(self):
  x=sample()
  for r in x["cases"]:r["proposed"]=False
  self.assertFalse(review(x)["accepted"])
if __name__=="__main__":unittest.main()
