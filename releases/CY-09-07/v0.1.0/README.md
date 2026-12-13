# DependencyWatch v0.1.0

Show where an application depends on a project whose maintenance status or
support window needs review. DependencyWatch reads a local dependency
snapshot and lists the shortest path from each application to the
component. It does not query repositories, run packages, or rank CVEs.

**Catalogue:** CY-09-07 — Open-source project health and dependency risk  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python dependency_watch.py example.json --as-of 2026-12-13 --fail-on-findings

The example flags an archived component the application uses indirectly,
and exits 1 with the optional gate. Invalid input exits 2; a valid report
otherwise exits 0. Use - as filename to read stdin.

## Inputs and results

Supply roots (component IDs), components and thresholds. Component rows
have id, depends_on (known component IDs), status (maintained, archived or
unknown), observed_release, and support_through. Dates use YYYY-MM-DD or
null when unknown. Thresholds are release_age_days and support_warning_days
(whole days from 0 to 3,650). Cycles are traversed once per root without
looping. Different shortest paths are resolved consistently by ID.

The report distinguishes archived or unknown maintenance, missing release
or support evidence, stale observed releases, and expired or soon-expiring
support. These are review signals derived from the export, not a
comprehensive assessment of project health. Supply version-specific IDs
when the same project is present in multiple versions. Limits: 16 MB,
100 roots, 20,000 components and 100,000 dependency edges.

Use it for dependency change reviews and support handoffs. Public code
makes each decision auditable. Run `python tests.py`, verify SHA256SUMS
and see LICENSE and NOTICE.
