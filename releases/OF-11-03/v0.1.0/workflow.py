# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
pin="96bcec06264976f37460779acf28c5a7cfe8a3c0aae11a8ffcee05c0bddf08c6"
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
    cer=Path(d)/"public.pem"
    cer.write_bytes(Path(sys.argv[1] if len(sys.argv)>1 else "/etc/ssl/certs/ISRG_Root_X1.pem").read_bytes())
    def run(p,at):
        r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("cert_turnover.py")),str(cer),p,"--as-of",at],capture_output=True,text=True,timeout=15)
        assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
        return r.returncode,json.loads(r.stdout)
    c,o=run(pin,"2026-12-14");assert c==0 and o["not_after"]=="2035-06-04"
    c,o=run("0"*64,"2035-06-01");assert c==1 and set(o["flags"])=={"fingerprint_mismatch","renewal_due"}
    print("workflow: parsed actual public ISRG Root X1; pin accepted, wrong pin and renewal deadline held")
