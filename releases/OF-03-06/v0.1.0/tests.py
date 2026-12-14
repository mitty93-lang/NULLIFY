# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from class_admission import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_unregistered(self):
  x=sample();x["approved"].pop();self.assertEqual(review(x)["holds"],1)
 def test_duplicate(self):
  x=sample();x["receipts"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_empty(self):
  x=sample();x["receipts"]=[];self.assertEqual(review(x)["holds"],36)
if __name__=="__main__":unittest.main()
