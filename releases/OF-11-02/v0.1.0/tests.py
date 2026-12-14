# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from transfer_gate import assess
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x["receipts"].append(x["receipts"][0])
  with self.assertRaises(ValueError):assess(x)
 def test_override_prohibited(self):
  x=sample();x["receipts"][1]["observed"]="block"
  x["overrides"]=[dict(test="check-1",policy=x["policy"],expires=x["as_of"],approval="a")]
  self.assertFalse(assess(x)["ready"])
 def test_override_cannot_replace_evidence(self):
  x=sample();x["receipts"].pop(0)
  x["overrides"]=[dict(test="check-0",policy=x["policy"],expires=x["as_of"],approval="a")]
  self.assertFalse(assess(x)["ready"])
if __name__=="__main__":unittest.main()
