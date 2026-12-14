# VolumeCover v0.1.0

## About
Compare encryption and backup freshness across cloud volumes in a saved export. A cloud operations team can use the report to separate confirmed exposure, stale backups and missing evidence without granting the tool access to the account. The package publishes source and tests so teams can review how results are assigned.

## Quick start
Unzip, then run `python volumecover.py example.json` with Python 3.9+. Two of the three sample volumes require review. Run `python tests.py` to reproduce validation.

## Input and output
Supply UTF-8 JSON with as_of (YYYY-MM-DD), max_backup_age_days, and volumes. Each row has account, volume, encrypted (boolean or null), and latest_backup (YYYY-MM-DD or null). Use a common observation date and opaque identifiers. A backup at the exact threshold is current. Unknown encryption and an unobserved backup are separate from confirmed disabled encryption and a stale backup. The report does not inspect backup contents or certify restore readiness. It checks up to 50,000 records and 8 MiB. Exit 2 indicates invalid or unreadable input.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
