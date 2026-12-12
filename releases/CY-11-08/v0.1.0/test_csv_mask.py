import csv,io,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from csv_mask import token,transform,CREDIT
ROOT=Path(__file__).parent
KEY=bytes(range(32))
class Tests(unittest.TestCase):
    def test_mask_and_blank(self):
        s=io.StringIO((ROOT/"example.csv").read_text());out=io.StringIO()
        self.assertEqual(transform(s,out,["contact"]),3)
        a=list(csv.DictReader(io.StringIO(out.getvalue())))
        self.assertEqual([r["contact"] for r in a],["[MASKED]","[MASKED]",""])
        self.assertEqual(a[0]["team"],"Research")
    def test_token_stability_and_domains(self):
        x=token(KEY,"a","col","value")
        self.assertEqual(x,token(KEY,"a","col","value"))
        self.assertNotEqual(x,token(KEY,"b","col","value"))
        self.assertNotEqual(x,token(KEY,"a","different","value"))
        self.assertNotEqual(x,token(KEY[::-1],"a","col","value"))
    def test_join_tokens(self):
        s=io.StringIO((ROOT/"example.csv").read_text());out=io.StringIO()
        transform(s,out,["customer_id"],KEY,"team-a")
        a=list(csv.DictReader(io.StringIO(out.getvalue())))
        self.assertEqual(a[0]["customer_id"],a[2]["customer_id"])
        self.assertNotEqual(a[0]["customer_id"],a[1]["customer_id"])
    def test_quoted_fields(self):
        s=io.StringIO('id,notes\na,"first, line\nsecond line"\n',newline="");out=io.StringIO(newline="")
        transform(s,out,["id"]);self.assertEqual(next(csv.DictReader(io.StringIO(out.getvalue())))["notes"],"first, line\nsecond line")
    def test_rejects_bad_headers(self):
        with self.assertRaises(ValueError):transform(io.StringIO("a,a\n1,2\n"),io.StringIO(),["a"])
    def test_rejects_missing_column(self):
        with self.assertRaises(ValueError):transform(io.StringIO("a,b\n1,2\n"),io.StringIO(),["c"])
    def test_rejects_duplicate_select(self):
        with self.assertRaises(ValueError):transform(io.StringIO("a,b\n1,2\n"),io.StringIO(),["a","a"])
    def test_cli_counts_and_preserves_original(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t,"out.csv");data=ROOT/"example.csv";before=data.read_bytes()
            c=[sys.executable,str(ROOT/"csv_mask.py"),str(data),str(out),"--column","contact"]
            r=subprocess.run(c,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(r.stderr.strip(),CREDIT)
            self.assertEqual(json.loads(r.stdout)["rows"],3);self.assertEqual(data.read_bytes(),before)
            keep=out.read_bytes();r=subprocess.run(c,capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(out.read_bytes(),keep)
    def test_cli_rolls_back_bad_row(self):
        with tempfile.TemporaryDirectory() as t:
            data=Path(t,"input.csv");out=Path(t,"out.csv")
            data.write_text("a,b\n1,2\n3\n")
            r=subprocess.run([sys.executable,str(ROOT/"csv_mask.py"),str(data),str(out),"--column","a"],capture_output=True)
            self.assertEqual(r.returncode,2);self.assertFalse(out.exists())
    def test_invalid_key_length(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t,"out.csv");key=Path(t,"key");key.write_bytes(b"short")
            r=subprocess.run([sys.executable,str(ROOT/"csv_mask.py"),str(ROOT/"example.csv"),str(out),"--column","contact","--mode","token","--key-file",str(key),"--scope","job"],capture_output=True)
            self.assertEqual(r.returncode,2);self.assertFalse(out.exists())
    def test_cli_token(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t,"out.csv");key=Path(t,"key");key.write_bytes(KEY)
            r=subprocess.run([sys.executable,str(ROOT/"csv_mask.py"),str(ROOT/"example.csv"),str(out),"--column","contact","--mode","token","--key-file",str(key),"--scope","job"],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertNotIn("ava@example.invalid",out.read_text())
