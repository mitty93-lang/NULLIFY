# OpsHandoff v0.1.0

Before handing a small business's security operations to a provider, check whether the agreed controls, routine support and incident escalation have been exercised, and whether each gap has a named owner. OpsHandoff compares two saved records and prints a handoff decision plus an owner-routed review queue. Use it at onboarding, renewal, or after an escalation drill.

`python OpsHandoff.py policy.json accepted.json --as-of 2026-12-16T00:30:00Z` prints a ready decision. Replace `accepted.json` with `held.json` to see missing control evidence, a support drill using the wrong channel, and an incident acknowledgment one minute beyond the deadline. Included examples are original synthetic records. After fixing the service gaps, collect new results, write a new evidence file, and run again. Preserve the original inputs and reports for comparison.

Python 3.10+ standard library. Use a policy sourced independently from the operating evidence. Both JSON inputs use `schema: 1`; required objects and their fields are shown in the examples. Use an opaque evidence reference instead of contact information or incident contents. Timestamps are UTC to the second. Acknowledgment exactly on deadline and evidence exactly on the freshness boundary pass. A failed exercise, expired observation, wrong channel, late or absent required acknowledgment, or missing evidence triggers exit 1. Bad schema/data or inconsistent timestamps trigger exit 2. Ready is exit 0. Save the resulting report as JSON if desired. Run `python workflow.py` to verify the examples from the extracted package.

Initial NULLIFY OF-19-04 implementation: saved-record handoff review only. It neither verifies provider assertions independently nor delivers managed monitoring, support or emergency response. It does not contact, provision or modify any system.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
