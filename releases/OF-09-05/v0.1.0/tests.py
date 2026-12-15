# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from runner_boundary import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_missing_pool(self):
  x=sample();x["runners"]=x["runners"][7:];self.assertEqual(check(x)["missing_pools"],["build"])
 def test_mutable(self):
  x=sample();x["registries"][0]["immutable"]=False;self.assertEqual(check(x)["held"],7)
 def test_duplicate(self):
  x=sample();x["registries"]*=2
  with self.assertRaises(ValueError):check(x)
if __name__=="__main__":unittest.main()
