import unittest
from baseline_rollout import review
from workflow import plan
class Test(unittest.TestCase):
 def test_duplicate(self):
  x=plan();x["results"].append(x["results"][0])
  with self.assertRaises(ValueError):review(x)
 def test_exact_day(self):
  x=plan();x["exceptions"][0]["expires"]=x["as_of"]
  self.assertTrue(review(x)["ready"])
 def test_missing_cannot_except(self):
  x=plan();x["results"].pop(-2)
  self.assertFalse(review(x)["ready"])
 def test_scope(self):
  x=plan();x["exceptions"][0]["endpoint"]="unknown"
  with self.assertRaises(ValueError):review(x)
if __name__=="__main__":unittest.main()
