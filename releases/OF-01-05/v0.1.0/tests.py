# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from plane_separation import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["edges"]*=2
  with self.assertRaises(ValueError):check(x)
 def test_unknown(self):
  x=sample();x["edges"].append(["tenant","unknown"])
  with self.assertRaises(ValueError):check(x)
 def test_cycle(self):
  x=sample();x["edges"].append(["console","broker"]);self.assertEqual(check(x)["held"],0)
if __name__=="__main__":unittest.main()
