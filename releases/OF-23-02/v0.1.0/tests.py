# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from small_desk import classification
class Tests(unittest.TestCase):
 def test_bad_output(self):self.assertEqual(classification(0,False,1),"evidence_error")
 def test_hold(self):self.assertEqual(classification(3,True,3),"held")
 def test_clean(self):self.assertEqual(classification(0,True,1),"passed")
if __name__=="__main__":unittest.main()
