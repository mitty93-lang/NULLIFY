# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from browser_disposition import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["receipts"]*=2
  with self.assertRaises(ValueError):check(x)
 def test_low(self):
  x=sample();x["receipts"][0]["counts"]["allow"]=9
  self.assertEqual(check(x)["held"],1)
 def test_bool(self):
  x=sample();x["receipts"][0]["counts"]["allow"]=True
  with self.assertRaises(ValueError):check(x)
if __name__=="__main__":unittest.main()
