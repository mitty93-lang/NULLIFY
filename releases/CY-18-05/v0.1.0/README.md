# GrantLedger v0.1.0

## About
Check saved AI agent tool assignments against an approval register before handing them to a deployment reviewer. The report shows unmatched permissions, approvals that expire before assignments, approval or owner drift and missing independent review. Public source describes the checks without executing agents or tools.

## Quick start
Unzip and run `python grantledger.py example.json` with Python 3.9+. One assignment matches its register; the other outlives its approval and counts its owner as a reviewer. Run `python tests.py`.

## Prepare exports
Supply as_of, register and assignments. Approval rows have agent, tool, operation, effect (read/write), owner, approval, expires and min_reviewers. Assignment rows add id and reviewers, use effective_until instead of expires, and omit min_reviewers. Use opaque IDs and exact permissions: no wildcard syntax. Writes require at least one independent reviewer under a registered rule. Owner and agent IDs do not count as independent. The report checks recorded policy and review identifiers; it does not enforce permissions, verify reviewer identities, run tools or grant access.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
