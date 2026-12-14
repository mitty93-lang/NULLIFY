# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from schema_custody import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["inventory"].append(x["inventory"][0])
  with self.assertRaises(ValueError):check(x)
 def test_maximum(self):
  self.assertEqual(check(sample())["columns"][0]["minimum"],"restricted")
 def test_no_content(self):
  x=sample();x["inventory"][0]["value"]="test"
  with self.assertRaises(ValueError):check(x)
if __name__=="__main__":unittest.main()
