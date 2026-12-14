import unittest,sqlite3,tempfile
from pathlib import Path
from contextlib import closing
from restore_ledger import parse,verify
class Tests(unittest.TestCase):
 def test_duplicate(self):
  with self.assertRaises(ValueError):parse('{"a":1,"a":2}')
 def test_identifier(self):
  with self.assertRaises(ValueError):parse('{"x.y":1}')
 def test_bool(self):
  with self.assertRaises(ValueError):parse('{"a":true}')
 def test_missing_and_sidecars(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"recovery.sqlite"
   with closing(sqlite3.connect(p)) as con:
    con.execute("CREATE TABLE expected(value)")
    con.commit()
   self.assertEqual(verify(p,{"missing":0})["checks"][0]["status"],"missing")
   Path(str(p)+"-wal").touch()
   with self.assertRaises(ValueError):verify(p,{"expected":0})
if __name__=="__main__":unittest.main()
