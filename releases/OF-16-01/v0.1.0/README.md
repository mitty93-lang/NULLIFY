# EvidenceCalendar v0.1.0

## About
Turn a control register and its latest verified review dates into an evidence queue and importable iCalendar to-do file. GRC coordinators can preserve overdue work and hand a short, consistent schedule to control owners. The package publishes the due-date and stable identifier rules.

## Quick start
Unzip and run `python evidencecalendar.py example.json` with Python 3.9+. The sample lists one overdue evidence review and one due today, leaving an out-of-horizon task off the list. Run `python evidencecalendar.py example.json --format ics > evidence.ics` to create a local RFC 5545 task file. Run `python tests.py` to verify the format.

## Prepare the register
Supply as_of, calendar_id, horizon_days and controls with control, owner, opening_due, cadence_days and last_review. Use opaque IDs and YYYY-MM-DD dates or null for the last review when none is verified. The next review is due on opening_due or last_review plus cadence_days, whichever is later. Only one next review is output per control; overdue reviews stay visible. Keep calendar_id stable within a register. iCalendar DUE uses an all-day date, so client display conventions can vary; use the JSON for explicit overdue versus today status. The file contains VTODO records and no alarms, attendee messages, links or recurrence rules. It does not import directly or schedule any online task.

Format reference: [RFC 5545, VTODO](https://www.rfc-editor.org/rfc/rfc5545.html#section-3.6.2).

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
