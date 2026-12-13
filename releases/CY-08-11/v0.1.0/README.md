# FixFold v0.1.0

Combine duplicate defect reports into one queue that shows who owns the
fix and when it is due. FixFold matches normalized offline finding exports
without contacting a scanner, tracker, or affected system.

**Catalogue:** CY-08-11 — Defect triage and remediation workflows  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11+ and no additional packages. Extract the ZIP and run:

    python fix_fold.py example.json --as-of 2026-12-13T12:45:00Z

The example reports one merged overdue issue with conflicting owners and
two original source IDs. Use - as filename to read stdin; 
--fail-overdue exits 1 when any active issue is overdue. Exit 2 means an
invalid or unreadable export; exit 0 denotes a valid report otherwise.

## Inputs and queue logic

Provide findings and sla_days in a JSON object. The SLA map has critical,
high, medium, low and info keys whose values are whole days from 0–3,650.
Each finding requires source, id, asset, location, rule, severity,
observed (UTC YYYY-MM-DDTHH:MM:SSZ), state (open or closed), and
owner (identifier or null). Normalize rule IDs and locations across
sources and send only the current observation for each source/ID.
Temporary or vendor-specific IDs remain visible in the report.

Grouping uses exact asset, location and rule. Any open record keeps a
group active. For active groups, the earliest open observation starts
the SLA clock and the highest open severity sets its duration. A due date
becomes overdue only once it has passed. Source disagreement stays
visible; the tool does not guess which team or scanner is authoritative.
Limits: 24 MB and 100,000 records. Reports retain identifying metadata.

Use it for an application security inbox, engineering handoffs or
defect cleanup after migrations. Open source lets engineers verify how
reports were grouped and reproduce each remediation date. Run
`python tests.py` and check SHA256SUMS, LICENSE and NOTICE.
