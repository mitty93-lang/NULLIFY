# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from tensor_inventory import CREDIT, MAX_HEADER, inspect_header, inventory


def blob(header, padding=b""):
    raw = (json.dumps(header).encode() if isinstance(header, dict) else header) + padding
    return len(raw).to_bytes(8, "little") + raw


def desc(shape, begin, end, dtype="U8"):
    return {"dtype": dtype, "shape": shape, "data_offsets": [begin, end]}


def check(header, size, padding=b""):
    raw = blob(header, padding)
    return inspect_header(io.BytesIO(raw), len(raw) + size)


class HeaderTests(unittest.TestCase):
    def test_payload_is_never_read(self):
        raw = blob({"a": desc([4], 0, 4)})
        class HeaderOnly(io.BytesIO):
            def read(self, count=-1):
                if count < 0 or self.tell() + count > len(raw):
                    raise AssertionError("payload read attempted")
                return super().read(count)
        result = inspect_header(HeaderOnly(raw + b"data"), len(raw) + 4)
        self.assertEqual(result["header_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(result["declared_payload_bytes"], 4)

    def test_scalar_empty_and_padding(self):
        result = check({"z": desc([], 0, 2, "I16"), "a": desc([0, 7], 0, 0)}, 2, b"  ")
        self.assertEqual([r["name"] for r in result["tensors"]], ["a", "z"])

    def test_private_metadata_not_in_report(self):
        result = check({"__metadata__": {"private": "secret"}}, 0)
        self.assertEqual(result["metadata_field_count"], 1)
        self.assertNotIn("secret", json.dumps(result))
        self.assertNotIn("private", json.dumps(result))

    def test_nonstring_metadata(self):
        with self.assertRaises(ValueError):
            check({"__metadata__": {"private": 5}}, 0)

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check(b'{"__metadata__":{"a":"first","a":"second"}}', 0)

    def test_header_bounds_and_prefix(self):
        for data in (b"short", (MAX_HEADER + 1).to_bytes(8, "little"), blob(b" {}"), blob(b"{}")[:-1]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                inspect_header(io.BytesIO(data), len(data))

    def test_overlap_gap_and_trailing(self):
        for entries, size in [
            ({"a": desc([2], 0, 2), "b": desc([2], 1, 3)}, 3),
            ({"a": desc([1], 1, 2)}, 2),
            ({"a": desc([1], 0, 1)}, 3),
        ]:
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                check(entries, size)

    def test_shape_bounds(self):
        for shape in ([True], [2.5], [-1], [1 << 64], [1] * 65, [(1 << 64) - 1, 2]):
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                check({"a": desc(shape, 0, 1)}, 1)

    def test_unsupported_dtype(self):
        with self.assertRaisesRegex(ValueError, "unsupported"):
            check({"a": desc([1], 0, 1, "UNKNOWN")}, 1)

    def test_offsets(self):
        for begin, end in ((1, 0), (0, 2), (False, 1)):
            with self.subTest(offsets=(begin, end)), self.assertRaises(ValueError):
                check({"a": desc([1], begin, end)}, 1)

    def test_escaped_invalid_unicode(self):
        with self.assertRaises(ValueError):
            check(b'{"__metadata__":{"a":"\\ud800"}}', 0)

    def test_cli_end_to_end(self):
        base = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "demo.safetensors"
            subprocess.run([sys.executable, str(base / "make_example.py"), str(f)],
                           check=True, capture_output=True)
            run = [sys.executable, str(base / "tensor_inventory.py"), str(f)]
            p = subprocess.run(run, check=True, text=True, capture_output=True)
            self.assertIn(CREDIT, p.stderr)
            self.assertEqual(json.loads(p.stdout)["files"][0]["tensor_count"], 2)
            p = subprocess.run([*run, str(Path(tmp) / "missing")], text=True, capture_output=True)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(p.stdout, "")

    def test_directory_rejected(self):
        with self.assertRaisesRegex(ValueError, "regular"):
            inventory(Path(__file__).parent)
