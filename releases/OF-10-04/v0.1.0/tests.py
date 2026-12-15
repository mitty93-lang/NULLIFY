# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from namespace_baseline import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  p,s=sample();s["items"]*=2
  with self.assertRaises(ValueError):review(p,s)
 def test_invalid_version(self):
  p,s=sample();p["ns-0"]["version"]="latest"
  with self.assertRaises(ValueError):review(p,s)
 def test_unscoped(self):
  p,s=sample();del p["ns-0"];self.assertEqual(review(p,s)["held"],0)
if __name__=="__main__":unittest.main()
