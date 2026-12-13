# FleetReady v0.1.0

See which managed devices need an upgrade and which need a fresh inventory
check. FleetReady compares exported device snapshots against your team's
OS version, storage encryption and management requirements. It never
contacts, enrolls, configures, or removes a device.

**Catalogue:** CY-02-06 — Unified endpoint management and mobile device management  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python fleet_ready.py example.json --as-of 2026-12-13

The example identifies one device that needs remediation and one with no
snapshot. Use - as filename for stdin. Add --fail-on-issues to exit 1
for unresolved devices or unknown snapshots. Invalid input exits 2;
otherwise a valid report exits 0.

## Input and output

Use a JSON object with rules, devices and snapshots arrays. A platform rule
has platform, minimum_version, encrypted, managed and freshness_days.
Encryption and management values are booleans indicating which controls
are required. Each device has id, owner and platform. Each snapshot has
id, observed (YYYY-MM-DD), version, encrypted and managed. Use one latest
snapshot per device and numeric versions with 1–4 components, as compared
within its single declared platform. Dates refer to export observations.

The report separates unknown policies, missing or stale records and
current noncompliance. A snapshot exactly as old as the configured limit
still counts as fresh. A stale snapshot does not prove current settings.
Provide identifiers that are safe for your intended report audience.
Limits: 24 MB, 100,000 rows per array and 3,650 days of freshness.

Use it to plan rollout waves and target verification. Public code lets
device teams reproduce each readiness decision. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
