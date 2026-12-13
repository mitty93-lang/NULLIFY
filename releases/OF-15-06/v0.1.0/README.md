# NULLIFY ChainHarbor Backup Recovery Planner v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue offering OF-15-06, Managed backup and disaster recovery.

## About

During recovery, the newest backup entry may point to an older backup that is unavailable. ChainHarbor reads a backup catalogue and creates a restore sequence for each workload from the newest complete chain at or before a requested cutoff. It also shows which newer candidates were blocked and compares the usable recovery point to a workload's recovery-point age goal. Backup operators can use it to prepare a clean-room restore, triage missing ancestors in daily operations, or explain to stakeholders why the newest listed backup cannot be selected. The open source and examples let infrastructure teams check the selection logic without sending backup inventory to an external service.

## Quick start

Extract the release ZIP. With Python 3.10 or newer, run:

```sh
python chainharbor.py catalogue-example.json policy-example.json --as-of 2026-12-12T06:00:00Z
python -m unittest discover -v
```

The example selects the orders full, differential, then incremental backup, with one blocked newer record. It marks billing recoverable but too old, and warehouse unrecoverable because the full backup is quarantined. No restoration is run.

## Reference

- Catalogue file: a `backups` list. Each row has unique `id`, `workload`, `kind` (full, differential, incremental), `parent` (null only for full), `recovery_point` (whole-second UTC), and `status` (available, missing, quarantined). Parent IDs must be from the same workload and have an earlier recovery time. A differential's parent must be full. Incremental rows can follow a full, differential or incremental if the backup system declares that dependency.
- Policy file: a nonempty `workloads` list of workload identifiers and integer `max_age_seconds` goals. Identifiers are opaque and case-sensitive. Unrequested workloads are counted and not planned.
- Selection: use the newest complete chain at or before the cutoff. For equal recovery times, choose the shorter chain, then the lexically first backup ID. Completion is inferred only from the available status of exact ancestors in the supplied export. Rows after the cutoff do not qualify. The report intentionally surfaces failed candidates at least as recent as the chosen one, or all failed candidates if no chain is available.
- Review: `older_than_goal` means a complete sequence exists but misses the age goal; `unrecoverable` means no complete sequence appears in the supplied catalogue as of the cutoff. Verify the underlying media and vendor restore sequence before use; the tool has no access to payloads, signatures, storage, schedulers, credentials or live systems.
- Exit 0 means JSON was generated. Exit 2 means invalid input. With `--require-goals`, exit 3 means the report was generated and at least one workload missed its goal. Each input is limited to 16 MiB and 50,000 rows; each selected chain is limited to 10,000 backups. Treat catalogue identifiers as potentially sensitive.

Research context: [NIST SP 800-34 Rev. 1, Contingency Planning Guide](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final). The examples are fictional, the implementation is original, and the standard library is the sole dependency. License: LicenseRef-NULLIFY-Attribution-1.0.
