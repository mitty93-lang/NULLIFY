# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from posture_rollup import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_extra(self):
  x=sample();x["candidate"][0]["control"]="stray"
  with self.assertRaises(ValueError):review(x)
 def test_bad_type(self):
  x=sample();x["baseline"][0]["value"]=0
  with self.assertRaises(ValueError):review(x)
 def test_persistent(self):
  x=sample();x["baseline"][0]["value"]=x["candidate"][0]["value"]=True
  self.assertEqual(review(x)["owner_queue"][0]["status"],"persistent_drift")
if __name__=="__main__":unittest.main()
