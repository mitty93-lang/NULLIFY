# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import datetime as d,unittest
from cert_turnover import assess,pem_check
class Tests(unittest.TestCase):
 def test_private(self):
  with self.assertRaises(ValueError):pem_check(b"-----BEGIN PRIVATE KEY-----")
 def test_expired(self):
  self.assertEqual(assess("a","a",d.date(2026,3,2),d.date(2026,1,1),d.date(2026,3,1),5),["expired"])
 def test_boundary(self):
  self.assertEqual(assess("a","a",d.date(2026,3,1),d.date(2026,1,1),d.date(2026,3,1),0),["renewal_due"])
if __name__=="__main__":unittest.main()
