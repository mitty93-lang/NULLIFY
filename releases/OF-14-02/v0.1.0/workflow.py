# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import json,subprocess,sys,tempfile
from pathlib import Path
def run(path):
 return subprocess.run([sys.executable,"-I","BriefRoute.py","watch.json",str(path)],capture_output=True,text=True)
a=run("accepted.json");assert a.returncode==0,a.stderr
assert [r["disposition"] for r in json.loads(a.stdout)["briefs"]]==["analyst_review","not_routed"]
b=run("held.json");assert b.returncode==1,b.stderr
v=json.loads(b.stdout)["briefs"][0]
assert v["source_families"]==["Vendor"]
assert v["findings"]==["stale","needs_independent_corroboration","unclassified_source"]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"future";s=json.loads(Path("accepted.json").read_text());s["briefs"][0]["date"]="2026-12-17";p.write_text(json.dumps(s))
 assert run(p).returncode==2
assert run("accepted.json").stdout==a.stdout
print("Five workflow outcomes passed: routed, off-topic, duplicate-source/stale holds, future rejection, deterministic rerun")
