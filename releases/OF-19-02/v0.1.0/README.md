# NULLIFY ShiftLedger v0.1.0

## About

ShiftLedger reviews a handoff plan shared by an internal security operations center and an external partner. SOC leads and vCISOs can use it before a shift change to spot uncovered hours, tickets assigned to someone off duty, and blocked escalation routes. It runs offline on a roster and ticket export adapted to the documented JSON format. Open source lets both teams review the same rules and reproduce the findings without sharing a helpdesk account.

**OF-19-02: Co-managed security operations center**  
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Quick start

Use Python 3.10+ with no packages. Run from the extracted ZIP:

```sh
python shiftledger.py example.json
python shiftledger.py example.json --format csv
```

The example reports no analyst coverage from 12:00 to 13:00 UTC and an off-duty owner for INC-432. The partner lead remains available as the priority route. Exit 1 is expected for this example. Use JSON for actionable contacts and CSV for a review queue.

## Plan and review rules

- Supply `start`, `end`, and `check_at`. Timestamps include seconds and a UTC offset or Z. The window is start-inclusive, end-exclusive. The check instant is within it.
- `coverage` defines a unique `team` and `role` with a positive `min_on_duty`. `shifts` carries `team`, `role`, `person`, `start` and `end`. The coverage sweep counts each person once per rule, even with overlapping shifts.
- `routes` defines each `priority` and ordered `targets`, each with `team` and `role`. The report finds periods where nobody on any target is scheduled. For an open ticket with an issue, it selects one contact from the first on-duty target at the check instant, ordered by contact ID within that target.
- `tickets` takes a unique `id`, `priority`, `team`, optional `owner` (use null for unassigned), `state` (`open` or `resolved`) and `due` (timestamp or null). It flags open tickets due at or before the check instant. A scheduled owner must be on duty in the ticket's team.
- Exit 0 is a clean plan, 1 is a finding, 2 is invalid input. JSON and CSV include the plan's SHA-256. Use opaque staff IDs in exports. ShiftLedger reads scheduled coverage; it does not infer attendance, modify tickets, or send notifications.

Limits: 4 MiB, 366-day window, 20,000 shifts, 20,000 tickets, and 25,000 gap rows. Split long or high-volume windows for a bounded report. Run `python -m unittest -v` for regression tests and `sha256sum -c SHA256SUMS` for file verification. Rebuild the ZIP with `python package.py` (output beside the release directory).

Context: [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) covers incident response planning as part of cybersecurity risk management. ShiftLedger implements an operator-defined handoff check with its own data schema. License: LicenseRef-NULLIFY-Attribution-1.0.
