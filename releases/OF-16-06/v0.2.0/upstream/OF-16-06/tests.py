# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from covenant_review import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_self(self):
  x=sample();x["exceptions"][0]["approver"]="TEAM-A"
  self.assertEqual(review(x)["held"],1)
 def test_future(self):
  x=sample();x["evidence"][0]["date"]="2026-12-16"
  with self.assertRaises(ValueError):review(x)
 def test_duplicate(self):
  x=sample();x["evidence"]*=2
  with self.assertRaises(ValueError):review(x)
if __name__=="__main__":unittest.main()
