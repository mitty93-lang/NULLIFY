# WalletDrill v0.1.0

## About
Reconcile saved digital-wallet recovery exercise receipts with the current policy and reference fingerprint. Operations and audit teams can distinguish stale revision tests, tabletop records, fingerprint changes and missing independent review without accessing a wallet or handling funds. The public source and examples explain the result.

## Quick start
Unzip and run `python walletdrill.py example.json` with Python 3.9+. The example shows one matched record, one unavailable current-revision drill, and one tabletop lacking independent review. Run `python tests.py`.

## Prepare evidence
Supply as_of, policies (wallet, current_revision, public_metadata_sha256, max_age_days, owner, minimum_reviewers), and drills (wallet, revision, public_metadata_sha256, observed, receipt, method, result, reviewers). Record an opaque wallet ID and a SHA-256 fingerprint of non-secret public metadata. Never supply recovery phrases, addresses, private keys, balances or signing material. The latest current revision receipt is compared; a tabletop is kept distinct from a completed read-only dry run. This tool verifies record consistency only, not whether a wallet can spend or recover. It neither opens wallets nor connects to networks.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
