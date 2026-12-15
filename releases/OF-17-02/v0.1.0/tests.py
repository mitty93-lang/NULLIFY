# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from window_ledger import audit
from workflow import sample
class Tests(unittest.TestCase):
 def test_missing(self):
  x=sample();x["observed"].pop();self.assertEqual(audit(x)["held"],1)
 def test_case_separation(self):
  x=sample();x["approved"][0]["approver"]="SITE-OPERATOR"
  with self.assertRaises(ValueError):audit(x)
 def test_invalid_order(self):
  x=sample();x["observed"][0]["end"]=0
  with self.assertRaises(ValueError):audit(x)
if __name__=="__main__":unittest.main()
