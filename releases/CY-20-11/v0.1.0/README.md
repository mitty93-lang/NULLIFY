# SeatWeave v0.1.0

## About
Assign people to available security-training sessions without overbooking. Training coordinators can use it to seat staff in incident-response exercises or awareness workshops when different staff can attend different sessions. This is a defensive training-operations tool. Public source, sample data and tests let teams review the matching rules before using their own roster.

## Quick start
Unzip the release. With Python 3.9+ and no extra dependencies, run `python seatweave.py example.json`. The sample assigns general to beta and specific to alpha so both attend. `python tests.py` verifies matching, capacity, input checks and the packaged entry point.

## Input and output
Use UTF-8 JSON with sessions (id, seats) and people (id, available session IDs). IDs accept letters, digits, dots, hyphens and underscores; use internal roster IDs instead of names. Supply non-overlapping offerings for this one-session-per-person run. Availability is eligibility; it does not rank preferences. The tool returns maximum-cardinality deterministic assignments, unscheduled IDs with a reason, and unused seats. Tie-breaking is reproducible, not a fairness ranking. Exit 2 means invalid input or unreadable file, with no output report. Input is limited to 8 MiB, 5,000 records per array, and 100,000 availability edges.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the original NULLIFY terms.
