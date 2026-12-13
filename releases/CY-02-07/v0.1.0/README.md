# MobileSignal v0.1.0

Turn exported managed-mobile alerts into a review list with the device
owner, latest alert, and current triage state. MobileSignal never
connects to a device, changes settings, or performs containment.

**Catalogue:** CY-02-07 — Mobile threat defense  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python mobile_signal.py example.json --as-of 2026-12-13T21:15:00Z --fail-on-review

The example reports one active alert episode. With the gate, unresolved
or unmatched evidence exits 1. Invalid input exits 2; a valid report
otherwise exits 0. Use - as filename to read stdin.

## Inputs and triage

Supply devices, alerts and expires_hours (integer 1–720). Devices have
id and owner. Alerts have id, device, episode, kind, severity, state and
observed (UTC YYYY-MM-DDTHH:MM:SSZ). Normalize kind to device_integrity,
untrusted_install, malicious_profile or agent_disabled. Severity is
critical, high, medium or low; state is open or closed. Use stable,
opaque IDs and retain device details in the source system.

Use one episode identifier per device and alert family. The latest
observation decides the state. A stale open episode remains unresolved;
a genuine close clears it. Contradictory latest observations or multiple
alert kinds for one episode require review. Unknown device alerts are
listed by ID. This prepares a handoff, not proof of compromise or healthy
device status. Limits: 24 MB and 100,000 rows per array.

Public code makes the prioritization reproducible. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
