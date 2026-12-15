# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from event_bridge_map import convert
from workflow import sample
class Tests(unittest.TestCase):
 def test_bad_contract(self):
  x,r=sample()
  x["sources"]["alpha"]["fields"]["state"]["values"]["YES"]="other"
  with self.assertRaises(ValueError):convert(x,r)
 def test_unapproved_source(self):
  x,r=sample();r[0]["source"]="other"
  self.assertEqual(convert(x,r)["held"][0]["status"],"unknown_source_revision")
 def test_missing(self):
  x,r=sample();r[0]["data"]={}
  self.assertEqual(convert(x,r)["held"][0]["fields"],["state"])
if __name__=="__main__":unittest.main()
