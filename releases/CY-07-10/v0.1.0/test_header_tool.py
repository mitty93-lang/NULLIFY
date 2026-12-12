import json,subprocess,sys,unittest
from pathlib import Path
from header_tool import CREDIT,headers,compare,render_nginx
ROOT=Path(__file__).parent
def read(n):return json.loads((ROOT/n).read_text())
def base(**extra):return {"schema":"nullify.http-header-policy.v1",**extra}
class Tests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(len(headers(base())),3)
    def test_static_csp_matches_frame_policy(self):
        self.assertTrue(headers(base(frame="SAMEORIGIN",static_csp=True))["Content-Security-Policy"].endswith("'self'"))
    def test_nginx_uses_always(self):
        rendered=render_nginx(headers(base()))
        self.assertTrue(all(line.endswith(" always;") for line in rendered.splitlines()))
    def test_fixture_matches(self):
        self.assertTrue(compare(headers(read("example.json")),read("capture.json"))["passed"])
    def test_duplicates(self):
        c=read("capture.json");c["responses"][0]["headers"].append(["X-Content-Type-Options","nosniff"])
        self.assertEqual(compare(headers(read("example.json")),c)["responses"][0]["findings"],[{"header":"X-Content-Type-Options","issue":"duplicate"}])
    def test_http_hsts_detection(self):
        c=read("capture.json");c["responses"][0]["scheme"]="http"
        self.assertEqual(compare(headers(read("example.json")),c)["responses"][0]["findings"],[{"header":"Strict-Transport-Security","issue":"hsts_on_http"}])
        c["responses"][0]["headers"].pop()
        self.assertTrue(compare(headers(read("example.json")),c)["passed"])
    def test_missing_and_other_value(self):
        c=read("capture.json");c["responses"][0]["headers"].pop(0);c["responses"][0]["headers"][0][1]="no-referrer"
        self.assertEqual({x["issue"] for x in compare(headers(read("example.json")),c)["responses"][0]["findings"]},{"missing","different"})
    def test_input_rejects_unapproved_settings(self):
        for p in (base(referrer="custom"),base(static_csp="yes"),base(hsts={"max_age":True,"include_subdomains":False})):
            with self.subTest(p=p),self.assertRaises(ValueError):headers(p)
    def test_cli_hsts_requires_context(self):
        r=subprocess.run([sys.executable,str(ROOT/"header_tool.py"),"generate",str(ROOT/"example.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,"")
    def test_cli_generate(self):
        r=subprocess.run([sys.executable,str(ROOT/"header_tool.py"),"generate",str(ROOT/"example.json"),"--https-server"],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(r.stderr.strip(),CREDIT)
        self.assertIn('add_header Strict-Transport-Security "max-age=86400" always;',r.stdout)
    def test_cli_check(self):
        r=subprocess.run([sys.executable,str(ROOT/"header_tool.py"),"check",str(ROOT/"example.json"),str(ROOT/"capture.json")],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertTrue(json.loads(r.stdout)["passed"])
