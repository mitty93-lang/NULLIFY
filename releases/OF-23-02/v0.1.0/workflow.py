# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,sqlite3,subprocess,sys,tempfile
from pathlib import Path
from contextlib import closing
root=Path(__file__).resolve().parent
if __name__=="__main__":
 with tempfile.TemporaryDirectory() as d:
    d=Path(d); db=d/"copy.sqlite"
    with closing(sqlite3.connect(db)) as con:
        con.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY)");con.execute("INSERT INTO jobs VALUES (1)");con.commit()
    (d/"counts").write_text('{"jobs":1}')
    (d/"endpoint").write_text(json.dumps(dict(as_of="2026-12-14",controls=["updates"],endpoints={"unit":"pilot"},
        results=[dict(endpoint="unit",control="updates",status="pass",evidence="update-receipt")],exceptions=[])))
    mail=d/"mail"
    def run():
        p=subprocess.run([sys.executable,"-I",str(root/"small_desk.py"),"--endpoint",str(d/"endpoint"),"--mail",str(mail),
                          "--restore",str(db),"--restore-plan",str(d/"counts"),"--owner","help-desk"],capture_output=True,text=True,timeout=30)
        assert "Adam Joseph Rivers, CEO & Founder" in p.stderr
        return p.returncode,json.loads(p.stdout)
    mail.write_text('{"policies":[{"id":"mail-example","txt_records":["v=DMARC1; p=reject"]}]}')
    c,o=run();assert c==0 and all(v=="passed" for v in o["lanes"].values()),o
    mail.write_text('{"policies":[{"id":"mail-example","txt_records":[]}]}')
    (d/"counts").write_text('{"jobs":2}')
    c,o=run();assert c==1 and o["lanes"]=={"endpoint":"passed","mail":"held","recovery":"held"},o
    print("workflow: three actual bundled tools passed; missing DMARC evidence and incomplete restore each blocked")
