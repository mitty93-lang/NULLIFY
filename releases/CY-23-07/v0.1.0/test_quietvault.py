import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile
import quietvault as q

P="Test passphrase only: blue sky over a clear meadow."


class Tests(unittest.TestCase):
    def test_restores_nested_empty_and_unicode_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);root=p/"source";root.mkdir()
            (root/"empty").mkdir();(root/"entrée.txt").write_bytes(b"private example")
            (root/"inner").mkdir();(root/"inner"/"example.bin").write_bytes(bytes(range(77)))
            a=p/"vault.age";r=q.seal(root,a,P)
            self.assertNotIn(b"private example",a.read_bytes())
            self.assertEqual(r, q.restore(a,p/"restored",P))
            self.assertEqual(q.scan(root),q.scan(p/"restored"))
            self.assertTrue((p/"restored"/"empty").is_dir())

    def test_wrong_passphrase_no_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/"source").mkdir();a=p/"vault.age";q.seal(p/"source",a,P)
            with self.assertRaisesRegex(ValueError,"authentication"):
                q.restore(a,p/"no-output",P+"different")
            self.assertFalse((p/"no-output").exists())

    def test_tamper_never_restores(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/"source").mkdir();a=p/"vault.age";q.seal(p/"source",a,P)
            b=bytearray(a.read_bytes());b[-6]^=0x1;a.write_bytes(b)
            with self.assertRaises(ValueError):q.restore(a,p/"no-output",P)
            self.assertFalse((p/"no-output").exists())

    def test_no_overwrite_and_source_exclusion(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);root=p/"source";root.mkdir();a=p/"vault.age"
            with self.assertRaisesRegex(ValueError,"outside"):q.seal(root,root/"archive.age",P)
            a.write_bytes(b"original file")
            with self.assertRaises(FileExistsError):q.seal(root,a,P)
            self.assertEqual(a.read_bytes(),b"original file")

    def test_untrusted_paths(self):
        for x in ("../x","/x","a:b","foo/a ","foo/con.txt","a//b","foo\\bar"):
            with self.subTest(x=x),self.assertRaises(ValueError):q.valid_path(x)

    def test_duplicate_and_missing_parents(self):
        for d,files in ([[],{"../file":b"x"}],[[],{"d/file":b"x"}], [[],{"X":b"x","x":b"y"}]):
            with self.subTest(d=d,paths=list(files)),self.assertRaises(ValueError):
                q.unpack(q.build(d,files))

    def test_zip_extra_member_rejected(self):
        raw=io.BytesIO(q.build([],{"doc":b"t"}))
        with ZipFile(raw,"a") as z:z.writestr("unexpected",b"t")
        with self.assertRaisesRegex(ValueError,"differ"):q.unpack(raw.getvalue())

    def test_refuses_source_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);root=p/"source";root.mkdir();file=p/"elsewhere";file.write_bytes(b"doc")
            (root/"link").symlink_to(file)
            with self.assertRaisesRegex(ValueError,"Symbolic"):q.scan(root)

    def test_cli_roundtrip_and_stderr_credit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);root=p/"source";root.mkdir();(root/"personal.txt").write_text("fixture data")
            key=p/"phrase";key.write_text(P+"\n");key.chmod(0o600)
            cmd=[sys.executable,"quietvault.py"];a=p/"backup.age"
            out=subprocess.run([*cmd,"backup",str(root),str(a),"--passphrase-file",str(key)],capture_output=True,check=True)
            self.assertIn(q.CREDIT.encode(),out.stderr)
            status=subprocess.check_output([*cmd,"verify",str(a),"--passphrase-file",str(key)],stderr=subprocess.DEVNULL)
            self.assertEqual(json.loads(status),json.loads(out.stdout))
            subprocess.run([*cmd,"restore",str(a),str(p/"restore"),"--passphrase-file",str(key)],capture_output=True,check=True)
            self.assertEqual((p/"restore"/"personal.txt").read_text(),"fixture data")

    def test_refuse_unbounded_work_factor(self):
        with self.assertRaisesRegex(ValueError,"Unsupported age envelope"):
            q.decrypt(b"age-encryption.org/v1\n-> scrypt qxKvcfCcGLU0fvk3mMFVmA 31\nrest\n",P)

    def test_private_passphrase_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"pass";p.write_text(P);p.chmod(0o644)
            with self.assertRaisesRegex(ValueError,"other users"):
                q.password(p,False)
