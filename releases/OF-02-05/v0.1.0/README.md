# FleetEvidence 0.1.0

See which managed endpoints lack fresh proof that required controls work, and separate time-limited approved exceptions from missing or failed checks. FleetEvidence reads a saved snapshot. It does not contact devices, change settings, or test controls itself.

Run `python fleet_evidence.py example.json` in the extracted archive using Python 3.10+. The included snapshot is a demonstration fixture, not real fleet data. For your fleet, use opaque asset IDs and export only results, times and evidence references from approved sources. Exit 0 means no action findings; exit 1 means review is needed; exit 2 means the input was invalid. Review any listed exceptions even on exit 0.

The JSON snapshot includes `as_of` (YYYY-MM-DD), `groups` mapping group IDs to required control IDs and maximum age in days, `assets` rows containing asset and group, `evidence` latest rows with asset/control, checked_on, status (pass/fail) and evidence_id, and `exceptions` rows with asset/control, approval_id and expires_on. An exception ends at the start of its expiry date and can cover a fresh failure, not missing or stale evidence. An invalid or unlisted asset/control reference blocks input. A control can be reviewed at the stated maximum age.

Change history: initial offline endpoint control assurance workflow. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
