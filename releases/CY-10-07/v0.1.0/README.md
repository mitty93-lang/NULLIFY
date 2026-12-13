# SaaSCensus v0.1.0

See which SaaS workspaces need a settings review and which need a fresh
export. SaaSCensus compares reported admin MFA, guest-link and audit-export
settings with the assigned policy. It never contacts or changes tenants.

**Catalogue:** CY-10-07 — SaaS security posture management  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python saas_census.py example.json --as-of 2026-12-13 --fail-on-issues

The example reports enabled guest links where policy requires them disabled.
With the optional gate, review, stale or missing records and unknown tenants
exit 1. Invalid data exits 2; a valid report otherwise exits 0. Use - as
source to read stdin.

## Inputs and results

Supply profiles, tenants and snapshots arrays. A profile has id,
max_age_days, and three boolean policies: require_admin_mfa,
disable_guest_links and require_audit_export. A tenant has id, owner,
and profile. A snapshot has tenant, observed (YYYY-MM-DD), admin_mfa,
guest_links and audit_export. Snapshot settings are booleans or null when
not reported. Provide one latest snapshot per tenant and normalize each
vendor setting before exporting it.

Stale snapshots are reported separately from current drift. Unknown
required fields are not silently treated as false. The tool checks supplied
records; it does not prove tenant policy enforcement. Limits: 24 MB and
50,000 rows per array. Share only approved tenant identifiers.

Use it in configuration handoffs and periodic tenant review. Public code
makes the decisions reproducible. Run `python tests.py`, verify SHA256SUMS
and see LICENSE and NOTICE.
