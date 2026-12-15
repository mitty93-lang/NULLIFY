# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);key,pub,artifact,sig=[root/n for n in ("throwaway.pem","approved.pem","sample","signature")]
        artifact.write_bytes(b"benign qualification artifact\n")
        def openssl(*s):subprocess.run(["openssl",*map(str,s)],capture_output=True,timeout=15,check=True)
        openssl("genpkey","-algorithm","EC","-pkeyopt","ec_paramgen_curve:P-256","-out",key)
        openssl("pkey","-in",key,"-pubout","-out",pub)
        openssl("dgst","-sha256","-sign",key,"-out",sig,artifact)
        digest=hashlib.sha256(artifact.read_bytes()).hexdigest()
        def run(expected):
            r=subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("seal_match.py")),str(artifact),str(sig),str(pub),expected],capture_output=True,text=True,timeout=20)
            assert "Adam Joseph Rivers, CEO & Founder" in r.stderr
            return r.returncode,json.loads(r.stdout)["status"]
        assert run(digest)==(0,"verified")
        artifact.write_bytes(b"changed artifact\n")
        assert run(digest)==(1,"digest_mismatch")
        assert run(hashlib.sha256(artifact.read_bytes()).hexdigest())==(1,"signature_not_verified")
        print("Actual P-256 signature and hash verified; modified bytes rejected with old and recomputed pins.")
