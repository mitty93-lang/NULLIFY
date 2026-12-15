# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from zone_register import audit
from workflow import sample
class Tests(unittest.TestCase):
 def test_unknown(self):
  x=sample();x["observed"][1]["asset"]="unapproved"
  self.assertEqual(audit(x)["held"],2)
 def test_duplicate(self):
  x=sample();x["observed"]*=2
  with self.assertRaises(ValueError):audit(x)
 def test_restriction_order(self):
  x=sample();x["observed"][0]["restrictions"].reverse();self.assertEqual(audit(x)["held"],0)
if __name__=="__main__":unittest.main()
