# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from workflow import example
from feed_accept import verify
class Tests(unittest.TestCase):
 def test_end_exclusion(self):
  x=example();x["events"][0]["time"]=x["end"]
  self.assertEqual(verify(x)["out_of_range_records"],1)
 def test_partial_window(self):
  x=example();x["bucket_seconds"]=700
  with self.assertRaises(ValueError):verify(x)
 def test_unknown_source(self):
  x=example();x["events"][0]["source"]="other"
  with self.assertRaises(ValueError):verify(x)
if __name__=="__main__":unittest.main()
