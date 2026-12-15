# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from control_trace import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["receipts"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_unapproved(self):
  x=sample();x["receipts"][0]["control"]="unapproved"
  with self.assertRaises(ValueError):review(x)
 def test_no_evidence(self):
  x=sample();x["receipts"]=[]
  self.assertEqual(review(x)["held"],12)
if __name__=="__main__":unittest.main()
