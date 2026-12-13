# PulseFence v0.1.0

Find security controls that stopped checking in, sent stale telemetry, or
reported a problem. PulseFence compares a declared control inventory with an
exported heartbeat snapshot. It needs no live account or network access.

**Catalogue:** CY-12-10 — Security observability and control health  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python pulse_fence.py example.json --as-of 2026-12-13T12:26:39Z

The example shows one fresh control and one silent control. Use - as the
filename for stdin. Add --fail-on-issues to return exit 1 if a configured
control is not fresh or an unknown control submitted data. Exit 2 means
invalid input. Otherwise the command exits 0.

## Input and output

Use a JSON object with controls, events and future_tolerance_seconds.
A control requires id, owner, cadence_seconds and grace_seconds. An event
requires control (a control ID), when (UTC YYYY-MM-DDTHH:MM:SSZ), and
health (ok, degraded or failed). Seconds are integers. Cadence must be
positive. Cadence and grace each cap at seven days; future tolerance caps
at one hour. Inputs allow up to 24 MB, 50,000 controls and 200,000 events.

PulseFence uses the latest acceptable event. A farther future timestamp
takes precedence and reports future_clock separately from the most recent
acceptable event. Otherwise no event is silent; an event older than cadence
plus grace is stale; a recent degraded or failed event is unhealthy.
The report retains the last known status even when an event is stale.
Exact duplicate event rows are counted; contradictory rows at the same
time reject the input. Unrecognized IDs are listed separately.

Teams can compare heartbeat exports before shift handoff, investigate clock
drift, and catch missing coverage before assuming a control is healthy.
Public code makes the freshness rules and decisions independently reviewable.
Run `python tests.py`, check SHA256SUMS, and see LICENSE and NOTICE.
