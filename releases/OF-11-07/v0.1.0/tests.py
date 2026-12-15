# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from retention_transit import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_cycle(self):
  x=sample();x["flows"].append(["backup","intake"])
  with self.assertRaises(ValueError):review(x)
 def test_unknown(self):
  x=sample();x["flows"].append(["backup","other"])
  with self.assertRaises(ValueError):review(x)
 def test_independent(self):
  x=sample();x["flows"]=[]
  self.assertTrue(all(r["worst_parent"] is None for r in review(x)["stores"]))
if __name__=="__main__":unittest.main()
