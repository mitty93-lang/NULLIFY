# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from receipt_join import correlate
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["source_a"].append(x["source_a"][0])
  with self.assertRaises(ValueError):correlate(x)
 def test_reverse_gap(self):
  x=sample();x["source_a"].pop()
  self.assertEqual(correlate(x)["findings"][0]["flags"],["missing_source_a"])
 def test_no_payload(self):
  x=sample();x["source_a"][0]["payload"]="ignored"
  with self.assertRaises(ValueError):correlate(x)
if __name__=="__main__":unittest.main()
