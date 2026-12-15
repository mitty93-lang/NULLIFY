# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from lot_handoff import reconcile
from workflow import sample
class Tests(unittest.TestCase):
 def test_cycle(self):
  x=sample();x["lots"][0]["parent"]="split-0"
  with self.assertRaises(ValueError):reconcile(x)
 def test_missing_parent(self):
  x=sample();x["lots"][1]["parent"]="missing"
  self.assertEqual(reconcile(x)["held"],1)
 def test_empty_receipt(self):
  x=sample();x["lots"][4]["receipt"]=None
  self.assertEqual(reconcile(x)["held"],1)
if __name__=="__main__":unittest.main()
