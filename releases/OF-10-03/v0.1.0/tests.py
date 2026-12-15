# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from guardrail_tree import assess
from workflow import sample
class Tests(unittest.TestCase):
 def test_cycle(self):
  x=sample();x["zones"][0]["parent"]="department"
  with self.assertRaises(ValueError):assess(x)
 def test_unknown(self):
  x=sample();x["zones"][1]["parent"]="missing"
  with self.assertRaises(ValueError):assess(x)
 def test_reordered(self):
  x=sample();x["zones"].reverse();self.assertEqual(assess(x)["held"],0)
if __name__=="__main__":unittest.main()
