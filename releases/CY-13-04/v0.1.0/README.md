# NULLIFY PatchQueue v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-13-04, Patch prioritization and remediation tracking.

## About

PatchQueue turns an existing list of affected assets into an ordered remediation queue. It joins a locally supplied CISA Known Exploited Vulnerabilities (KEV) catalogue, shows internally overdue work, and makes missing owners visible. Infrastructure teams can use it to prioritize a patch window or prepare an owner handoff. It does not discover vulnerabilities, touch assets, or distribute exploitation instructions. The source and data contract are public so operators can reproduce the sorting logic without sending inventory elsewhere.

## Quick start

Extract the ZIP and use Python 3.10 or newer:

```sh
python patchqueue.py --stdin --as-of 2026-12-13 < example-input.json
python patchqueue.py --stdin --as-of 2026-12-13 --format csv < example-input.json > patch-queue.csv
python -m unittest -v
```

The sample has three open findings, including two KEV entries and one locally overdue item. It excludes the completed finding with recorded evidence. The open item missing an owner remains in the queue.

## Inputs and operation

Supply a CISA KEV JSON export and a separate inventory object as positional file paths, or one JSON object containing `kev` and `inventory` with `--stdin`. The inventory has a `findings` array with unique `id` and asset/CVE pairs. Fields include opaque `asset` and `owner`, `criticality` (critical, high, normal), `exposure` (internet, internal, unknown), and `state` (open or remediated). A remediated row must contain an `evidence_ref` identifier. An unassigned owner or missing `local_target` date uses null. Dates are YYYY-MM-DD.

KEV membership sorts first, then local overdue status, declared criticality, exposure, earliest local target and stable asset/CVE identifiers. This is a deterministic queue for the supplied scope, not a vulnerability score. CISA due dates are displayed separately from local targets and never set a local deadline. The report records KEV snapshot age and input digests; use a current authorized export and validate affected status before acting. Only identifiers, current metadata and due dates are emitted; KEV prose and evidence contents are not copied.

Exit 0 means output was written. Exit 2 means the export was invalid. With `--require-owned`, exit 3 means the report was written and open items remain unassigned. Inputs are limited to 32 MiB each and 50,000 rows per array.

Reference: [CISA KEV catalogue](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) and [CISA JSON feed](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json). The package example is an abbreviated format fixture with invented asset inventory and sample dates, not a live KEV export. Standard-library Python; LicenseRef-NULLIFY-Attribution-1.0.
