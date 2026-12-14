# CustodyHandoff v0.1.0

## About
Reconcile offline digital-asset custody handoff metadata from an opening registry and a chronological receipt export. An operations reviewer can see where a sender is not the current recorded custodian or witness IDs are not distinct. Public source makes state transitions reproducible.

## Quick start
Unzip and run `python custodyhandoff.py example.json` with Python 3.9+. The example accepts the team-a to team-b record and rejects the next record because a participant also appears as a witness. Run `python tests.py` to verify.

## Input and output
Supply opening rows (asset, custodian, time) and handoffs (asset, receipt, from, to, witness_a, witness_b, time). Use opaque IDs and UTC seconds. Never include private keys, recovery phrases or signing material. The tool reports the last internally consistent documented custodian, not proof of legal ownership, real witnessing or account control. It does not connect to wallets or networks.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
