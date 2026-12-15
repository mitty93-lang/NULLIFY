# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from enrollment_proof import audit
from workflow import sample
class Tests(unittest.TestCase):
 def test_future(self):
  x=sample();x["receipts"][0]["recovery_drill_date"]="2026-12-16"
  with self.assertRaises(ValueError):audit(x)
 def test_scope(self):
  x=sample();x["receipts"][0]["application"]="other"
  with self.assertRaises(ValueError):audit(x)
 def test_no_secret_fields(self):
  x=sample();x["receipts"][0]["secret"]="excluded"
  with self.assertRaises(ValueError):audit(x)
if __name__=="__main__":unittest.main()
