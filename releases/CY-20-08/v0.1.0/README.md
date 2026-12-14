# MergerRegistry v0.1.0

## About
Reconcile domain ownership and service inventories during a business merger. Security integration leads can locate overlapping names, owner conflicts, and written decisions that no longer match the source owners. Public source provides a repeatable review.

## Quick start
Unzip and run `python mergerregistry.py example.json` with Python 3.9+. The sample finds two one-sided entries and an overlapping domain with a matching recorded decision. `python tests.py` verifies the tool.

## Input and output
Prepare UTF-8 JSON with primary and incoming arrays of domain, owner and service, plus decisions with domain, primary_owner, incoming_owner, target_owner, approved_by and expires. ASCII DNS names match case-insensitively, not by suffix. Use opaque owner and service IDs. Review the displayed decision expiry before relying on it; a matching record does not verify current authority or date. The tool performs no DNS lookups or writes and does not transfer ownership.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
