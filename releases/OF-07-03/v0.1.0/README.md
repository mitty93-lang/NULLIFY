# BrowserWave v0.1.0

Compare a managed-browser rollout plan with exported installation and policy-revision evidence. Find overdue devices, expired policy exceptions and devices that are still in their rollout window. No browser, operating system or device settings change.

Run `python browser_wave.py example.json` with Python 3.10+. The bundled fixture uses opaque identifiers and demonstration records. Input `as_of` (YYYY-MM-DD), `waves` (wave, revision, due), `inventory` (device, wave, installed, revision), and `exceptions` (device, from_revision, to_revision, expires, receipt). installed is a boolean; a missing browser must have null revision, an installed browser an opaque revision. One inventory record and at most one exception per device. An exception covers only the observed-to-required revision pair and expires at the start of that date; it cannot waive an absent installation. The rollout due date is inclusive.

Exit 0 no overdue findings, 1 follow-up required, 2 invalid input. Local output includes per-wave status counts and an itemized review queue. Use exported fleet IDs, not personal names or network details.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
