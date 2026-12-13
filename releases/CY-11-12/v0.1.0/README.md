# NULLIFY Data Residency Route Mapper v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-11-12.

## About

A dataset can start in an approved location and still travel somewhere unexpected through a replica, backup or processor. This tool lets data governance teams, security engineers and vCISOs turn an export of those routes into a review queue. It shows the shortest documented route to each destination with a missing or disallowed location. Compare the queue before a cloud migration or use it to triage newly added storage and backup destinations. This release fits the data governance and cloud security market. Publishing the source and sample files lets reviewers reproduce the result or adapt it to internal infrastructure without uploading inventory to a service.

## Quick start

Download and extract the complete release ZIP. With Python 3.10 or newer, run:

```sh
python residency_mapper.py policy.json inventory.json
python residency_mapper.py policy.json inventory.json --format csv > review.csv
```

The example contains two datasets and five declared routes. Its report contains three review rows: a backup reached through a replica in a disallowed location, a processor with no recorded location, and a route whose source cannot be reached from the declared origins. The second dataset's access to the same backup location is permitted by its own rule.

## Reference

- Policy: a `location_rules` array of `class` and nonempty `allowed_locations` lists. IDs use exact case-sensitive labels. The command does not expand regions or country groupings.
- Inventory: `nodes` list entries have `id` and `location` (or null), `datasets` entries have `id`, `class`, and one or more `origins`. `routes` entries declare an `id`, `dataset`, `source`, `destination`, and `operation` (storage, replica, backup, transfer, processing). Follow directions as declared; represent a bidirectional route as two records.
- JSON contains counts, evidence paths and input SHA-256 digests. CSV contains one basic triage row per finding with semicolon-separated evidence route IDs. Paths are ordered and tied shortest paths resolve deterministically. Unknown locations and affected origins are reported without suppressing further reachable destinations. Disconnected routes are separately visible.
- Exit code 0 means the report was generated. Exit code 2 means invalid input, such as a duplicate route or unknown endpoint. With `--require-clear`, exit code 3 means the report was generated and found review items. Split independent datasets across files if the 16 MiB, per-list 50,000-record or witness limits are exceeded.
- This is an offline analysis of supplied topology and policy, not network discovery, legal assessment, or proof that a provider or route complies with the stated policy. Supply complete and current route declarations and pseudonymize inventory before sharing results.

Run `python -m unittest -v` for qualification. Interpret geographic rules in the context of your own deployment. Background: [NIST SP 800-144](https://csrc.nist.gov/pubs/sp/800/144/final). Source, fixtures, validation evidence and checksums are included. License: LicenseRef-NULLIFY-Attribution-1.0.
