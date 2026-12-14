# RemediationDelta v0.1.0

## About
Reconcile two already-collected internal vulnerability assessment inventories without mistaking a missing observation for a fix. Defensive program owners can distinguish a newly reported finding, one still present, verified remediation, explicit confirmation gaps, and evidence conflicts. The source and sample records document the decision rules.

## Quick start
Unzip and run `python remediationdelta.py example.json` with Python 3.9+. The sample reports one verified fix, one incomplete asset export and one absent finding without a confirmation. Run `python tests.py`.

## Prepare the evidence
Supply baseline and current snapshots with date, assets (asset and coverage), and findings (asset, finding, severity, owner). Coverage is complete, partial or not_assessed; severity is a local 0–4 rank. Add separate verification records (asset, finding, receipt, verified, result) using confirmed_fixed, still_present or inconclusive. Use opaque internal finding IDs only. No addresses, vulnerable-version lists, payloads, reproduction procedures or external identifiers are needed. The program does not gather evidence, trigger assessments, verify receipt authenticity or interact with systems.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
