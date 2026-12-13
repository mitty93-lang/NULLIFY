# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import copy
import csv
import io
import json
import subprocess
import sys
import unittest
import uuid
from pathlib import Path

import stixbridge as w

HERE=Path(__file__).resolve().parent
EX=HERE/"example-stix.json"
DOC=json.loads(EX.read_bytes())
DATE="2026-12-03T00:00:00Z"
AS=w.timestamp(DATE)


def make(rows):
    return w.build(json.dumps(DOC|{"objects":rows}).encode(),AS)


class Interop(unittest.TestCase):
    def test_documentation_example(self):
        self.assertEqual(w.build(EX.read_bytes(),AS),json.loads((HERE/"example-result.json").read_bytes()))

    def test_exact_validity_boundary(self):
        r=copy.deepcopy(DOC["objects"][0])
        r["valid_until"]=DATE
        self.assertEqual(make([r])["skip_counts"],{"expired":1})
        r.pop("valid_until")
        r["valid_from"]=DATE
        self.assertEqual(make([r])["emitted"],1)

    def test_latest_as_of(self):
        a=DOC["objects"][0]
        b=a|{"modified":"2026-12-04T00:00:00Z","pattern":"[ipv4-addr:value = '192.0.2.18']"}
        self.assertEqual(make([b])["skip_counts"],{"version_not_available_as_of":1})
        self.assertEqual(make([a,b])["rows"][0]["value"],"192.0.2.17")
        b["modified"]=DATE
        self.assertEqual(make([b,a])["rows"][0]["value"],"192.0.2.18")

    def test_revocation_does_not_revive(self):
        a=DOC["objects"][0]
        b=a|{"modified":"2026-12-02T00:00:00Z","revoked":True}
        c=a|{"modified":DATE}
        self.assertEqual(make([a,b,c])["skip_counts"],{"revoked":1})

    def test_conflicting_version(self):
        a=DOC["objects"][0]
        b=a|{"pattern":"[ipv4-addr:value = '192.0.2.18']"}
        self.assertEqual(make([a,b])["skip_counts"],{"conflicting_latest_version":1})
        self.assertEqual(make([a,a])["emitted"],1)

    def test_marking_no_release(self):
        a=DOC["objects"][0]
        for attr in ("object_marking_refs","granular_markings"):
            with self.subTest(attr=attr):
                output=make([a|{attr:[]}])
                self.assertEqual(output["skip_counts"],{"marked":1})
                self.assertNotIn("192.0.2.17",json.dumps(output))

    def test_compound_qualifier_or_operator_are_not_widened(self):
        a=DOC["objects"][0]
        for p in (a["pattern"]+" WITHIN 10 SECONDS",a["pattern"]+" AND "+a["pattern"],"[ipv4-addr:value != '192.0.2.17']"):
            self.assertEqual(make([a|{"pattern":p}])["skip_counts"],{"outside_atomic_profile":1})

    def test_normalization_and_no_spreadsheet_formulas(self):
        self.assertEqual(w.atomic("[domain-name:value = 'Docs.Example.COM.']"),("domain","docs.example.com"))
        self.assertEqual(w.atomic("[ipv6-addr:value = '2001:0db8::001']"),("ipv6","2001:db8::1"))
        digest="F"*64
        self.assertEqual(w.atomic(f"[file:hashes.'SHA-256' = '{digest}']"),("sha256",digest.lower()))
        for x in ("=test.example.com","bad..example.com","example.com..","2001:db8::1%test","192.0.2.0/24"):
            key="ipv6-addr:value" if ":" in x else "domain-name:value"
            with self.subTest(x=x),self.assertRaises(ValueError):
                w.atomic(f"[{key} = '{x}']")

    def test_wrong_hash_and_address_family_rejected(self):
        for expression in ("[file:hashes.'SHA-256' = '123']","[ipv4-addr:value = '2001:db8::1']"):
            with self.assertRaises(ValueError):
                w.atomic(expression)

    def test_malformed_input_and_timestamp(self):
        for payload in (b'{"type":"bundle","type":"bundle"}',b'{"val":NaN}',b'[]',b" "[0:1]*(w.LIMIT+1)):
            with self.assertRaises(ValueError):
                w.build(payload,AS)
        a=DOC["objects"][0]
        self.assertEqual(make([a,a|{"modified":"invalid"}])["skip_counts"],{"invalid_version_history":1})

    def test_cli_csv_on_stdout_and_attribution_on_stderr(self):
        p=subprocess.run([sys.executable,str(HERE/"stixbridge.py"),str(EX),"--as-of",DATE,"--format","csv"],capture_output=True,check=True,text=True)
        rows=list(csv.DictReader(io.StringIO(p.stdout)))
        self.assertEqual((len(rows),rows[0]["value"]),(1,"192.0.2.17"))
        self.assertIn(w.ATTR,p.stderr)
        self.assertIn('"expired": 1',p.stderr)

    def test_large_batch_of_documentation_records(self):
        a=DOC["objects"][0]
        ns=uuid.UUID("36ac98c5-42c5-4fcb-80c8-e17a1c9756dd")
        rows=[a|{"id":"indicator--"+str(uuid.uuid5(ns,str(i)))} for i in range(10000)]
        r=make(rows)
        self.assertEqual(r["emitted"],10000)
        self.assertEqual({x["value"] for x in r["rows"]},{"192.0.2.17"})
