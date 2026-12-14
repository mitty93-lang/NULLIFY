# ControlDispatch v0.1.0

## About
Turn matching VolumeCover and FeedGrid results into one exception queue for continuous control assurance. Cloud, recovery and monitoring teams can see who should pick up stale backups, encryption issues and missing telemetry, without copying reports into a spreadsheet. Public source and fixtures expose the mapping and ordering.

## Quick start
Unzip and run `python controldispatch.py example.json` with Python 3.9+. The result has one unassigned encryption action, one overdue backup action and one assigned telemetry action. `python tests.py` verifies the package.

## Connect the tools
Run VolumeCover CY-10-01 and FeedGrid CY-19-04 first. Save their JSON outputs and insert them as objects named volume and feeds in the input document. Set the same YYYY-MM-DD as_of as VolumeCover; FeedGrid missing hours must be no later than that date. Supply an owners object keyed by volume-encryption, volume-backup and hourly-telemetry, with an opaque owner ID and a due date per staffed control. The tool never sends or assigns external tickets. It lists observations and owner/deadline state per exception, with unassigned items first, then overdue, then assigned. Retain the upstream report used to explain each observation. Invalid inputs return 2 and emit no queue.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
