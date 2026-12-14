"""Independent workflow: make realistic source data, back it up, validate, then reject data loss."""
import hashlib,json,sqlite3,subprocess,sys,tempfile
from pathlib import Path
from contextlib import closing
here=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    source,restore,plan=[root/n for n in ("primary.sqlite","restore.sqlite","plan.json")]
    with closing(sqlite3.connect(source)) as s, closing(sqlite3.connect(restore)) as target:
        s.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, memo TEXT NOT NULL)")
        s.execute("CREATE TABLE supplier (id INTEGER PRIMARY KEY)")
        s.executemany("INSERT INTO orders VALUES (?,?)",((n,"confirmed") for n in range(1,241)))
        s.execute("INSERT INTO supplier VALUES (1)")
        s.commit()
        s.backup(target)
    plan.write_text(json.dumps({"orders":240,"supplier":1}))
    def run():
        fingerprint=hashlib.sha256(restore.read_bytes()).hexdigest()
        r=subprocess.run([sys.executable,"-I",str(here/"restore_ledger.py"),str(restore),str(plan)],text=True,capture_output=True,check=False,timeout=15)
        assert hashlib.sha256(restore.read_bytes()).hexdigest()==fingerprint
        assert not list(root.glob("restore.sqlite-*"))
        return r.returncode,json.loads(r.stdout)
    code,report=run()
    assert code==0 and report["checks"][0]["observed"]==240
    with closing(sqlite3.connect(restore)) as altered:
        altered.execute("DELETE FROM orders WHERE id=240");altered.commit()
    code,report=run()
    assert code==1 and report["checks"][0]["observed"]==239
    print("workflow: SQLite",sqlite3.sqlite_version,"backup 240/240 passed; altered 239/240 rejected; verification changed no bytes")
