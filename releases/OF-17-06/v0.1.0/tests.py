# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from capsule_roster import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_unregistered(self):
  x=sample();x["inventory"].pop()
  self.assertFalse(check(x)["accepted"])
 def test_duplicate_device(self):
  x=sample();x["updates"]*=2
  with self.assertRaises(ValueError):check(x)
 def test_case_collision(self):
  x=sample();x["enrollment"][1]["identity"]=x["enrollment"][0]["identity"].upper()
  self.assertEqual(sum("enrollment_identity_collision" in r["holds"] for r in check(x)["devices"]),2)
if __name__=="__main__":unittest.main()
