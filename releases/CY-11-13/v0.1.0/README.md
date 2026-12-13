# CryptoHandoff v0.1.0

See which applications are ready to switch cryptography and which still
need an upgrade. CryptoHandoff matches an exported algorithm inventory
to your organization's approved replacement policy. Use it to coordinate
post-quantum migration without connecting to systems or handling keys.

**Catalogue:** CY-11-13 — Post-quantum migration and crypto agility  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11+ and no add-ons. Extract the ZIP and run:

    python crypto_handoff.py example.json --as-of 2026-12-13

The example shows one planned move and one blocked by missing platform
support. Its algorithm names are illustrative, not policy recommendations.
Use - as filename for stdin. Add --fail-on-issues to return exit 1 on
overdue, blocked or unmapped assets. Exit 2 means invalid or unreadable
inputs; otherwise a valid report returns 0.

## Inputs and decisions

Supply rules and assets arrays. A rule uses use, algorithm, replacement
and deadline. A rule with null replacement and deadline accepts the current
algorithm for that use. A transition must point to another accepting rule
for the same use and have a date (YYYY-MM-DD). Valid use values are
signature, key_establishment, symmetric and hash.

An asset has id, owner, use, algorithm, supported (list of declared
supported algorithm IDs) and criticality (1 highest to 5 lowest).
An unmapped algorithm needs policy clarification. A replacement is planned
if supported and not past due, or blocked if unsupported and not past due.
Overdue entries take priority and retain the separate support flag.
Exact case-sensitive IDs are required. Limits: 16 MB, 50,000 assets,
5,000 rules and 200 supported values per asset.

Use it for procurement planning, release coordination and migration
handoffs. The tool does not test algorithm support, select algorithms,
or assess cryptographic strength. Public code lets teams audit priority
and deadline decisions before acting. Run `python tests.py`, check
SHA256SUMS, and see LICENSE and NOTICE for attribution and terms.
