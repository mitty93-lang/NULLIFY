# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from dep_origin import check
from workflow import sample
class Tests(unittest.TestCase):
 def test_duplicates(self):
  x=sample();x["approved"]*=2
  with self.assertRaises(ValueError):check(x)
 def test_override(self):
  x=sample();r=x["evidence"][0];r["version"]="v2"
  x["mitigations"]=[dict(name=r["name"],version=r["version"],digest=r["digest"],owner="release-review",expires=x["as_of"],receipt="ref")]
  self.assertTrue(check(x)["accepted"])
  r["source"]="wrong"
  self.assertFalse(check(x)["accepted"])
 def test_unapproved(self):
  x=sample();x["evidence"][0]["name"]="other"
  self.assertFalse(check(x)["accepted"])
if __name__=="__main__":unittest.main()
