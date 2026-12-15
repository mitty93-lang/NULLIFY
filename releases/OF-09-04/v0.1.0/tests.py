# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from patch_queue import queue
from workflow import sample
class Tests(unittest.TestCase):
 def test_wrong_version_exception(self):
  x=sample();x["exceptions"][0]["observed"]="wrong";self.assertEqual(queue(x)["held"],1)
 def test_independent(self):
  x=sample();x["exceptions"][0]["approver"]="BUILD-TEAM";self.assertEqual(queue(x)["held"],1)
 def test_unknown_receipt(self):
  x=sample();x["exceptions"][0]["ticket"]="unknown"
  with self.assertRaises(ValueError):queue(x)
if __name__=="__main__":unittest.main()
