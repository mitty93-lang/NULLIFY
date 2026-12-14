# RestartWaves v0.1.0

## About
Organize the return of business services after a ransomware incident into limited-size waves. Incident coordinators supply the services cleared to restart and their upstream dependencies. The tool produces a handoff that shows who can go first and which services must wait. Public source and tests let recovery teams audit the ordering rules and adapt them to their exercises.

## Quick start
Unzip and run `python restartwaves.py example.json --lanes 2` with Python 3.9+. The example schedules identity, files, then billing, holding archive for clearance and audit for its dependency. Run `python tests.py` for reproducible validation.

## Input and output
Each service record requires service (a unique opaque ID), priority (0 is highest), cleared (true/false, set from your actual recovery review), and requires (dependency IDs). A wave cannot contain a dependent service and its predecessor. The top-ranked ready services fill each wave to the lane limit; this is deterministic ordering, not duration-based optimization. Review the planned and blocked lists before handing them to the recovery team. Nothing is restarted or accessed by the tool. Invalid graphs, unknown dependencies and malformed or oversized inputs return exit 2 and no report.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
