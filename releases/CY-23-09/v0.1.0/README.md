# AccountSteps v0.1.0

## About
Turn a local account-recovery event record into a handoff that shows the last confirmed step, time to restored access, and next procedural task. Use it for consumer account-recovery support or for a help desk reconciling separate notes. The source and fixtures are public for independent review.

## Quick start
Unzip and run `python accountsteps.py example.json` with Python 3.9+. The example shows access restored in 1,800 seconds; it remains open pending session review, and its early closure is marked out of order. Run `python tests.py` to check the released entry point and negative cases.

## Input and output
Use a UTF-8 JSON array with exact fields case, time, stage. Use an opaque case ID and RFC 3339 timestamps with seconds and an explicit offset. Record in order: reported, access_restored, sessions_reviewed, recovery_reviewed, closed. Finish access restoration in the provider’s official UI before recording the event. This tool works on records only and does not connect to accounts. A valid report returns 0; malformed records, ambiguous same-time events and unreadable inputs return 2 without emitting a report. The size limits are 8 MiB and 50,000 rows.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
