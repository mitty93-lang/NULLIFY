# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from mail_case_replay import assess
from workflow import sample
class Tests(unittest.TestCase):
 def test_repeat(self):
  x=sample();x["events"].append(x["events"][0])
  with self.assertRaises(ValueError):assess(x)
 def test_unknown(self):
  x=sample();x["events"][0]["mailbox"]="other"
  with self.assertRaises(ValueError):assess(x)
 def test_no_evidence(self):
  x=sample();x["events"]=[]
  self.assertEqual(assess(x)["unresolved"],12)
if __name__=="__main__":unittest.main()
