# CounterWindow v0.1.0

Review industrial monitor counter exports without querying devices or
collecting traffic. CounterWindow compares successive aggregate snapshots,
flags missing intervals or counter resets, and reports drop and error
budget overages when interval evidence is usable.

**Catalogue:** CY-17-02 — Industrial network monitoring  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python counter_window.py example.json --fail-on-issues

The example exceeds an interval error budget. Exit 1 means the optional
gate found an issue. Invalid data exits 2. Other valid results exit 0.
Use - as filename to read stdin.

## Input and interpretation

Provide monitors and samples arrays. A monitor has id, max_gap_seconds,
max_drop_basis_points (100 equals 1%) and max_errors. A sample has
monitor_id, when (UTC YYYY-MM-DDTHH:MM:SSZ), received, dropped and errors.
Counters are nonnegative integers. Select normalized success and drop
counts that are mutually exclusive; drop share is dropped divided by
received plus dropped in the interval. Limits are inclusive.

Out-of-order input is sorted, duplicate monitor timestamps reject the
export, and intervals with resets or excessive gaps have null deltas.
Fewer than two samples and unlisted monitors are reported separately.
No addresses, packet payloads or control commands are accepted. This
checks an offline export, not the availability or safety of live
equipment. Limits: 16 MB and 100,000 rows in either array.

Public code makes the calculations auditable. Run `python tests.py`,
verify SHA256SUMS and see LICENSE and NOTICE.
