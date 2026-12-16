import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from datetime import date
import retest_plan as p

D='2026-12-16'
B={"schema":"nullify.firmware.baseline/v1","device":"fixture-device","authority":"policy","approved_on":"2026-12-01","expires_on":"2027-01-01","controls":{k:{"sha256":"a"*64,"owner":"owner-"+k,"max_age_days":3} for k in p.fw.CONTROLS}}
O={"schema":"nullify.firmware.observation/v1","device":"fixture-device","observed_on":D,"controls":{k:{"sha256":"a"*64,"recorded_on":D,"source":"collector"} for k in p.fw.CONTROLS}}
def raw(x):return json.dumps(x,sort_keys=True).encode()
def run(o=None,b=None,t=D):
    b=raw(B if b is None else b);o=raw(O if o is None else o)
    return p.plan(b,o,p.digest(b),p.digest(o),date.fromisoformat(t))
class TestPlan(unittest.TestCase):
    def test_current(self):
        x=run();self.assertTrue(x['evidence_ready']);self.assertEqual(x['tickets'],[])
    def test_grouped_wrong_device_precedence(self):
        o=copy.deepcopy(O);o['device']='other';o['controls']={}
        x=run(o,t='2027-01-02')
        self.assertEqual(len(x['tickets']),1);self.assertEqual(x['tickets'][0]['status'],'wrong_device')
        self.assertEqual(len(x['tickets'][0]['controls']),4)
    def test_expired_no_control_classification(self):
        x=run(t='2027-01-01');self.assertEqual([t['status'] for t in x['tickets']],['baseline_outside_window'])
        self.assertEqual(x['tickets'][0]['owner'],'policy')
    def test_priority_and_owner(self):
        o=copy.deepcopy(O);o['controls']['secure_boot']['sha256']='b'*64
        o['controls']['tpm_pcr']['recorded_on']='2026-12-10'
        del o['controls']['firmware_image']
        o['controls']['firmware_inventory']['source']='policy'
        x=run(o)
        self.assertEqual([t['status'] for t in x['tickets']],['nonindependent_source','mismatch','missing','stale'])
        self.assertEqual(x['tickets'][1]['owner'],'owner-secure_boot')
    def test_retests_keep_ticket_id_until_clear(self):
        o=copy.deepcopy(O);r=o['controls'].pop('secure_boot');a=run(o)
        o['controls']['secure_boot']=dict(r,sha256='b'*64);b=run(o)
        self.assertEqual(a['tickets'][0]['ticket'],b['tickets'][0]['ticket'])
        self.assertEqual(run()['tickets'],[])
    def test_wrong_pins(self):
        b,o=raw(B),raw(O)
        for args in (('0'*64,p.digest(o)),(p.digest(b),'0'*64)):
            with self.assertRaisesRegex(ValueError,'pin mismatch'):p.plan(b,o,*args,date.fromisoformat(D))
    def test_duplicate_json_key(self):
        b,o=raw(B),raw(O).replace(b'"device":',b'"device":"bad","device":')
        with self.assertRaisesRegex(ValueError,'duplicate'):p.plan(b,o,p.digest(b),p.digest(o),date.fromisoformat(D))
    def test_no_evidence_values_in_output(self):
        x=raw(run());self.assertNotIn(b'fixture-device',x);self.assertNotIn(b'collector',x);self.assertNotIn(b'a'*64,x)
    def test_cli_holds(self):
        o=copy.deepcopy(O);o['controls'].pop('secure_boot')
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);b,z=d/'b.json',d/'o.json';b.write_bytes(raw(B));z.write_bytes(raw(o))
            cmd=[sys.executable,str(Path(p.__file__).resolve()),str(b),str(z),'--baseline-sha256',p.digest(raw(B)),'--observation-sha256',p.digest(raw(o)),'--as-of',D]
            c=subprocess.run(cmd,capture_output=True)
            self.assertEqual(c.returncode,1);self.assertIn(b'Adam Joseph Rivers',c.stderr)
            self.assertEqual(json.loads(c.stdout)['tickets'][0]['status'],'missing')
            z.write_bytes(b'{}');c=subprocess.run(cmd,capture_output=True)
            self.assertEqual(c.returncode,2);self.assertEqual(c.stdout,b'')
if __name__=='__main__':unittest.main()
