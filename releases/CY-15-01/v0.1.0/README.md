# ResponseQueue v0.1.0

Turn an incident task list into a shift handoff that shows who goes next,
what is waiting, and what is overdue. ResponseQueue runs offline against
a team-provided task export and does not execute response actions.

**Catalogue:** CY-15-01 — Incident management and response coordination  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Start here

Requires Python 3.11+ and no additional packages. Extract the ZIP and run:

    python response_queue.py example.json --as-of 2026-12-13T11:45:00Z --format text

The example lists one overdue ready task, one waiting task, and one completed
task. Drop --format text for JSON with equivalent ready, waiting and done
queues and per-owner totals; use - instead of the filename for stdin.

## Inputs, decisions and exits

An input JSON object contains an incident identifier and tasks array.
Each task has id, owner, title, priority (1 most urgent to 5 least urgent),
due, depends_on (list of task identifiers), and completed (UTC timestamp or
null). Times use YYYY-MM-DDTHH:MM:SSZ. An incomplete task becomes ready when
all direct dependencies have recorded completion; the report lists its own
unfinished dependencies if waiting. Overdue means incomplete and strictly
past due. Queues sort by overdue first, then priority, deadline and ID.

Duplicate IDs, missing prerequisites, dependency cycles, completion before
prerequisites, and completion after the report time reject the input.
Exit 0 means a valid report; exit 1 indicates overdue work when
--fail-overdue is set; exit 2 means invalid or unreadable input. Limits:
16 MB, 50,000 tasks, 100 dependencies per task. Use sanitized titles and
identifiers when sharing reports outside the incident team.

Useful for handoffs during security incidents, coordinated recovery and
incident exercises. Open source lets teams inspect the dependency logic
and reproduce the same report from the same snapshot. Run `python tests.py`
for the checks. See SHA256SUMS, LICENSE and NOTICE.
