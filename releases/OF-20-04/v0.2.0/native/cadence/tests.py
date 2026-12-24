# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest,datetime
from policy_cadence import audit,next_date
from workflow import sample
class Tests(unittest.TestCase):
 def test_year(self):self.assertEqual(next_date(datetime.date(2026,12,31),2).isoformat(),"2027-02-28")
 def test_future(self):
  x=sample();x["approvals"][0]["approved_on"]="2028-03-01"
  with self.assertRaises(ValueError):audit(x)
 def test_missing(self):
  x=sample();x["approvals"].pop();self.assertEqual(audit(x)["held"],1)
if __name__=="__main__":unittest.main()
