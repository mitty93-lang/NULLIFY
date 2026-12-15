# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from sender_roster import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["receipts"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_missing(self):
  x=sample();x["receipts"].pop()
  self.assertEqual(review(x)["held"],1)
 def test_unexpected(self):
  x=sample();x["receipts"][0]["test"]="other"
  self.assertEqual(review(x)["held"],1)
if __name__=="__main__":unittest.main()
