import unittest
from policy_diff_gate import resolve,parse_expected,compare
class Tests(unittest.TestCase):
 def test_default(self):self.assertEqual(resolve({"rules":[]},{"staff"},{"app"})["staff","app"],("deny",None))
 def test_first_match(self):
  d={"rules":[dict(id=i,groups=["staff"],services=["app"],action=a) for i,a in [("one","deny"),("two","allow")]]}
  self.assertEqual(resolve(d,{"staff"},{"app"})["staff","app"],("deny","one"))
 def test_incomplete(self):
  with self.assertRaises(ValueError):parse_expected({"groups":["staff"],"services":["app"],"expected":[]})
 def test_unknown(self):
  with self.assertRaises(ValueError):resolve({"rules":[dict(id="one",groups=["no"],services=["app"],action="allow")]},{"staff"},{"app"})
if __name__=="__main__":unittest.main()
