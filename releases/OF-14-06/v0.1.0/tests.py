# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from supplier_bulletin import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["bulletins"]*=2
  with self.assertRaises(ValueError):review(x)
 def test_scope(self):
  x=sample();x["bulletins"][0]["supplier"]="other"
  with self.assertRaises(ValueError):review(x)
 def test_reverse(self):
  x=sample();x["bulletins"][0]["timestamp"]=0
  with self.assertRaises(ValueError):review(x)
if __name__=="__main__":unittest.main()
