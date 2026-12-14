# CloudRoster v0.1.0

## About
Reconcile organization-wide account expectations with several cloud inventory exports. Platform governance teams can find missing owners, missing logging evidence and unregistered accounts while leaving partial provider snapshots explicitly unevaluated. Public source documents the account identity and comparison rules.

## Quick start
Unzip and run `python cloudroster.py example.json` with Python 3.9+. The sample has logging disabled on one observed account, a new account outside the registry, one partial export, and one missing provider export. Run `python tests.py` to verify.

## Connect your exports
Supply UTF-8 JSON: registry rows contain provider, account, owner, environment, logging_required. Each clouds entry contains provider, complete and accounts; observed account rows have account, owner, environment and audit_logging. Use null for unknown values and complete only when the export covers the intended inventory. Account IDs are scoped by provider. Reports list issues and counts without including authentication material. The program does not access cloud APIs or modify policies.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
