# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from filter_drift import evaluate
from workflow import example
class Tests(unittest.TestCase):
 def test_impossible(self):
  x=example();x["baseline"][0]["blocked"]=1001
  with self.assertRaises(ValueError):evaluate(x)
 def test_low_volume(self):
  x=example();x["current"][0].update(requests=50,blocked=5)
  self.assertFalse(evaluate(x)["accepted"])
 def test_exception_day(self):
  x=example();x["current"][0]["blocked"]=0
  x["exceptions"]=[dict(cohort="branch",category="restricted",expires=x["as_of"],approval="approval")]
  self.assertTrue(evaluate(x)["accepted"])
if __name__=="__main__":unittest.main()
