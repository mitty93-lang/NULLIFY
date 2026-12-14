import unittest
from review_closure import run
from workflow import sample
class Tests(unittest.TestCase):
 def test_missing(self):
  x=sample();x["decisions"].pop();self.assertEqual(run(x)["held"],1)
 def test_self(self):
  x=sample();x["scope"][0]["reviewer"]="STAFF"
  with self.assertRaises(ValueError):run(x)
 def test_removed(self):
  x=sample();x["decisions"][0].update(choice="remove",expires=None)
  self.assertEqual(run(x)["grants"][0]["status"],"closed_remove")
if __name__=="__main__":unittest.main()
