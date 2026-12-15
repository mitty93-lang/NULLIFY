# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from audit_shape import review
from workflow import sample
class Tests(unittest.TestCase):
 def test_sql_rejected(self):
  x=sample();x["exports"][0]["sql"]="excluded"
  with self.assertRaises(ValueError):review(x)
 def test_unplanned(self):
  x=sample();x["exports"][0]["database"]="new-scope"
  self.assertEqual(review(x)["unplanned"],1)
 def test_cross_format_duplicate(self):
  x=sample();x["exports"][8]["event_id"]=x["exports"][0]["receipt"]
  self.assertEqual(review(x)["duplicates"],1)
if __name__=="__main__":unittest.main()
