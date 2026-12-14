# WorkloadRenewal v0.1.0

## About
Build an ownership and renewal queue for service identities from two saved inventories. Platform teams can spot provider records that point to missing identities, disabled workloads with active credential records, and upcoming expirations. No secret material is required; public source and tests document the matching rules.

## Quick start
Unzip, then run `python workloadrenewal.py example.json` with Python 3.9+. The sample shows seven actions, including an orphaned credential record and a seven-day renewal. Verify with `python tests.py`.

## Prepare the inventories
Save UTF-8 JSON with as_of, window_days, identities and credentials. Identity records have identity, owner and enabled, with null for an unassigned owner. Credential records have credential, identity, expires and active: use opaque record IDs only, never secrets. Dates use YYYY-MM-DD and null means no expiry is known. The tool joins identities exactly and reports clear review reasons. An absent active record is a reconciliation question, not proof that a service is broken. It does not issue, disable, rotate, or read credentials. Invalid input exits 2.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
