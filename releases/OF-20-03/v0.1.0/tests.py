# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from maturity_steps import plan
from workflow import sample
class Tests(unittest.TestCase):
 def test_unknown(self):
  x=sample();x["controls"][0]["depends"]=["missing"]
  with self.assertRaises(ValueError):plan(x)
 def test_at_target(self):
  x=sample();x["controls"][2]["current"]=1
  self.assertEqual(len(plan(x)["waves"]),2)
 def test_zero_capacity(self):
  x=sample();x["capacity"]=0
  with self.assertRaises(ValueError):plan(x)
if __name__=="__main__":unittest.main()
