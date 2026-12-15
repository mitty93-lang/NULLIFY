# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from release_sequence import audit
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicate(self):
  x=sample();x.append(x[0])
  with self.assertRaises(ValueError):audit(x)
 def test_format(self):
  x=sample();x[0]["sha256"]="some-value"
  with self.assertRaises(ValueError):audit(x)
 def test_shuffle(self):self.assertEqual(audit(list(reversed(sample())))["held"],0)
if __name__=="__main__":unittest.main()
