# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from duty_coverage import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["staffing"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_reverse(self):
  x=sample();x["staffing"][0]["end"]=10
  with self.assertRaises(ValueError):review(x)
 def test_outside(self):
  x=sample();x["staffing"].append(dict(role="night",start=0,end=50,receipt="other"))
  self.assertEqual(review(x)["held"],0)
if __name__=="__main__":unittest.main()
