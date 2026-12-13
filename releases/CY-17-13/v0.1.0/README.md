# NULLIFY OT Restore Rehearsal Gate v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-17-13.

Use declared recovery policies and isolated exercise receipts to identify which industrial assets have evidence that meets both recovery time objective (RTO) and recovery point objective (RPO). The tool operates offline on the two JSON files you name. It never reads backup files, connects to equipment, or performs a restore.

```sh
python restore_gate.py policy.json rehearsals.json --as-of 2026-12-12T13:00:00Z
python restore_gate.py policy.json rehearsals.json --as-of 2026-12-12T13:00:00Z --require-qualified
python -m unittest discover -v
```

Use the included policy and rehearsal JSON as templates. Each policy asset specifies an opaque asset ID, baseline ID, asserted backup-bundle SHA-256, maximum evidence age, RTO and RPO in seconds. Each rehearsal records its asset, baseline, backup-bundle digest, unique exercise ID, simulated incident time, recovery completion time, and outcome. Successful receipts require the restored snapshot time; failed receipts use null. Timestamps are whole-second UTC. Use declared, authorized exports and avoid placing actual credentials or controller configuration in either file.

The latest receipt that matches the exact baseline and bundle digest determines the result. A tied latest finish time requires review rather than arbitrary selection. RTO compares the simulated incident time with completion time; RPO compares the restored snapshot time with the simulated incident time. Equality meets the threshold. A stale or failed receipt requires review; an older success cannot supersede a newer compatible failure. Incompatible receipts are counted separately; a newer receipt for the wrong baseline cannot qualify the policy asset.

JSON output includes reasons, input file SHA-256 values and per-asset metrics. The command exits 0 for a valid report, 2 for invalid input, or 3 with `--require-qualified` when any asset needs review. The gate measures the supplied evidence, not backup integrity or real-world recovery capability. Python 3.10+; standard library only.

Research reference: [NIST SP 1339, OT Backup Quick Start Guide](https://csrc.nist.gov/pubs/sp/1339/final). The implementation and fictional examples are original; no third-party code is bundled.

License: LicenseRef-NULLIFY-Attribution-1.0. See LICENSE and NOTICE.
