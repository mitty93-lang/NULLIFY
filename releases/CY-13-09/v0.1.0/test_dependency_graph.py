# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
# NULLIFY | Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from dependency_graph import NS,export,parse

ROOT=Path(__file__).resolve().parent
RAW=(ROOT/"example-inventory.json").read_bytes()
Q=lambda s:f"{{{NS}}}{s}"


def section(raw=RAW):
    return ET.fromstring(export(raw)).find(Q("graph"))


def data(node):
    return {x.attrib["key"]:x.text for x in node.findall(Q("data"))}


class Graph(unittest.TestCase):
    def setUp(self):
        self.doc=json.loads(RAW)

    def raw(self):
        return json.dumps(self.doc).encode()

    def test_importable_graphml(self):
        g=section()
        self.assertEqual((len(g.findall(Q("node"))),len(g.findall(Q("edge")))),(4,3))
        self.assertEqual(g.attrib["edgedefault"],"directed")

    def test_direction(self):
        g=section()
        names={n.attrib["id"]:data(n)["asset_id"] for n in g.findall(Q("node"))}
        self.assertIn(("checkout","store"),{(names[e.attrib["source"]],names[e.attrib["target"]])
                                            for e in g.findall(Q("edge"))})

    def test_exposure_exact(self):
        self.assertEqual({data(n)["asset_id"]:data(n)["exposure"] for n in section().findall(Q("node"))}
                         ["partner/catalog"],"partner")

    def test_attribution_and_hash(self):
        d=data(section())
        self.assertEqual(d["inventory_sha256"],hashlib.sha256(RAW).hexdigest())
        self.assertIn("Adam Joseph Rivers",d["attribution"])

    def test_xml_escaping(self):
        self.assertIn(b"Checkout &amp; Orders",export(RAW))
        self.assertIn("Checkout & Orders",[data(n)["label"] for n in section().findall(Q("node"))])

    def test_parallel_edges(self):
        self.doc["dependencies"].append({**self.doc["dependencies"][0],"relationship":"acknowledges"})
        self.assertEqual(len(section(self.raw()).findall(Q("edge"))),4)

    def test_opaque_ids(self):
        self.assertTrue(all(n.attrib["id"].startswith("n") and "/" not in n.attrib["id"]
                            for n in section().findall(Q("node"))))

    def test_missing_node(self):
        self.doc["dependencies"][0]["to"]="unknown"
        with self.assertRaisesRegex(ValueError,"endpoint"):parse(self.raw())

    def test_duplicate_dependency(self):
        self.doc["dependencies"].append(self.doc["dependencies"][0])
        with self.assertRaisesRegex(ValueError,"duplicate"):parse(self.raw())

    def test_rejects_illegal_xml_character(self):
        self.doc["assets"][0]["label"]="name\u0000"
        with self.assertRaisesRegex(ValueError,"label"):parse(self.raw())

    def test_rejects_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError,"duplicate JSON key"):
            parse(b'{"assets":[],"assets":[],"dependencies":[]}')

    def test_cli_contract(self):
        cmd=[sys.executable,str(ROOT/"dependency_graph.py")]
        a=subprocess.run([*cmd,str(ROOT/"example-inventory.json")],capture_output=True,check=True)
        self.assertEqual(a.stdout,export(RAW))
        self.assertIn(b"Adam Joseph Rivers",a.stderr)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"bad.json");p.write_text("{}")
            b=subprocess.run([*cmd,str(p)],capture_output=True)
            self.assertEqual((b.returncode,b.stdout),(2,b""))
