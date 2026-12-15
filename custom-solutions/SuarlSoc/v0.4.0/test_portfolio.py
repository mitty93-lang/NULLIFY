import datetime as dt
import json
import tempfile
from pathlib import Path
import unittest
import portfolio as p
NOW=dt.datetime(2026,1,1,tzinfo=dt.timezone.utc)
def state():
    return {"schema":"nullify.suarlhome.state.v1","utc":NOW.isoformat(),
            "protection":{"checks":[{"id":k,"status":"on"} for k in p.IDS]}}
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.m=p.modules()
    def test_pins(self):self.assertEqual(len(self.m),5)
    def test_assessment(self):self.assertEqual(p.assessment(state(),self.m,NOW)["status"],"pass")
    def test_unknown(self):
        s=state();s["protection"]["checks"][0]["status"]="unknown"
        r=p.assessment(s,self.m,NOW)
        self.assertEqual(r["status"],"review")
        self.assertEqual(r["detail"]["counts"]["missing_evidence"],1)
    def test_stale(self):
        self.assertEqual(p.evaluate(state(),None,self.m,NOW+dt.timedelta(hours=1))["components"][0]["status"],"unknown")
    def test_fim(self):
        a={"schema":"nullify-fim-v1","files":{"a":{"sha256":"a"*64,"size":1}},"skipped":[]}
        b={"schema":"nullify-fim-v1","files":{"a":{"sha256":"b"*64,"size":1}},"skipped":[]}
        self.assertEqual(p.fim([json.dumps(a).encode(),json.dumps(b).encode()],self.m)["detail"]["changed"],1)
    def test_sarif(self):
        d={"version":"2.1.0","runs":[{"tool":{"driver":{"name":"fixture"}},"results":[]}]}
        b=json.dumps(d).encode()
        self.assertEqual(p.sarif([b,b],self.m)["detail"]["sources"],1)
    def test_contract(self):
        r=p.contracts([b'{"type":"string"}',b'{"type":"string","enum":["a"]}'],self.m)
        self.assertEqual(r["status"],"review")
    def test_clock(self):
        b=b"segment,observation_id,local_seconds,reference_seconds,uncertainty_seconds\ns,a,0,1,0.001\ns,b,10,11,0.001\ns,c,20,21,0.001\ns,d,30,31,0.001\ns,e,40,41,0.001\n"
        self.assertEqual(p.clock([b],self.m)["detail"]["segments"],1)
    def test_optional(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);(base/"fim-baseline.json").write_text("{}")
            r=p.evaluate(state(),base,self.m,NOW)
            self.assertEqual(r["components"][1]["status"],"unknown")
            self.assertEqual(r["components"][2]["status"],"not-configured")
    def test_duplicate(self):
        with self.assertRaises(ValueError):p.decode(b'{"a":1,"a":2}')
    def test_escape(self):
        r=p.evaluate(state(),None,self.m,NOW);r["components"][0]["summary"]="<script>bad</script>"
        self.assertIn("&lt;script&gt;bad",p.render(r))
    def test_bound(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"f";f.write_bytes(b"abc")
            with self.assertRaises(ValueError):p.read(f,2)
if __name__=="__main__":unittest.main()
