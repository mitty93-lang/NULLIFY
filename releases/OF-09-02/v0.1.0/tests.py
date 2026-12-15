# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import unittest
from seal_match import public_key,verify
class Tests(unittest.TestCase):
 def test_reject_private_key(self):
  with self.assertRaises(ValueError):public_key(b"-----BEGIN PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----\n")
 def test_reject_pem_bundle(self):
  one=b"-----BEGIN PUBLIC KEY-----\nAAAA\n-----END PUBLIC KEY-----\n"
  with self.assertRaises(ValueError):public_key(one+one)
 def test_reject_pin_format(self):
  with self.assertRaises(ValueError):verify(b"file",b"signature",b"data","XYZ")
if __name__=="__main__":unittest.main()
