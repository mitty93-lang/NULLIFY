# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from patch_closeout import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_missing(self):
  x=sample();x["outcomes"].pop()
  self.assertEqual(check(x)["held"],1)
 def test_boundary(self):
  x=sample();x["outcomes"][0]["rollback_at"]=1797000600
  self.assertEqual(check(x)["held"],0)
 def test_duplicate(self):
  x=sample();x["plan"]*=2
  with self.assertRaises(ValueError):check(x)
if __name__=="__main__":unittest.main()
