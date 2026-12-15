# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from version_retest import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["retests"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_unapproved(self):
  x=sample();x["retests"][0]["build"]="unapproved"
  with self.assertRaises(ValueError):review(x)
 def test_future(self):
  x=sample();x["retests"][0]["tested_at"]=1001
  with self.assertRaises(ValueError):review(x)
if __name__=="__main__":unittest.main()
