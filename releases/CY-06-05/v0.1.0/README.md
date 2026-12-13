# GuestExpiry v0.1.0

Find expired guest access, unattended invitations, and missing sponsors
in collaboration workspace exports. GuestExpiry reads local metadata.
It never signs into a workspace or changes membership.

**Catalogue:** CY-06-05 — Collaboration and messaging security  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python guest_expiry.py example.json --as-of 2026-12-13 --fail-on-review

The example contains one expired guest and exits 1 with the optional
gate. A valid report without that gate exits 0. Invalid input exits 2.
Use - as filename for stdin.

## Inputs and decisions

Supply workspaces and memberships arrays. A workspace has id,
max_guest_days and pending_days (both 1–3,650). Each membership uses
workspace, guest, sponsor, state, invited, activated and expires. Use
opaque IDs and no names, addresses, or message content. Dates are
YYYY-MM-DD. Sponsor, activation and expiry may be null. States are
pending, active and revoked. Duplicate workspace/guest pairs reject input.

An active membership expires after the earlier of the supplied expiry
and the duration your policy permits, when those dates are known. The
expiry date itself is inclusive. Active access with an absent activation
or expiry is listed independently from confirmed expiration. A revoked
record stays visible outside the review gate. The report does not prove
the provider enforced expiry. Limits: 16 MB and 100,000 rows per array.

Run `python tests.py` to reproduce policy decisions, verify SHA256SUMS,
and see LICENSE and NOTICE.
