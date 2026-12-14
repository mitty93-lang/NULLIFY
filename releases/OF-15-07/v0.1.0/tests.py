# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from escalation_clock import assess
from workflow import sample
class Tests(unittest.TestCase):
 def test_early_fallback(self):
  x=sample();x["receipts"][1]["second"]=40
  self.assertFalse(assess(x)["ready"])
 def test_duplicate(self):
  x=sample();x["receipts"]*=2
  with self.assertRaises(ValueError):assess(x)
 def test_cutoff_inclusive(self):
  x=sample();x["receipts"][1]["second"]=60
  self.assertTrue(assess(x)["ready"])
if __name__=="__main__":unittest.main()
