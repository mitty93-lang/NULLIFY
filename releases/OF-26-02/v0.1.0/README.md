# SupportSpan v0.1.0

SupportSpan helps operations teams find installed open-source versions that need attention before support expires. It reconciles your approved support commitments, asset inventory, change dates, and anticipated coverage after a proposed upgrade.

Run `python support_span.py example.json` using Python 3.10+. The fictional example emits a monitored upcoming transition. Run `python tests.py` to repeat packaged CLI checks. No dependencies.

Use one matching record per asset and component and one commitment per component/version. Version strings match exactly; this tool never infers ordering or vendor support. Enter administrative coverage dates from your authoritative records and include an opaque source reference. A stated end date is inclusive. A change must leave the required calendar-day support interval. Input hash pins the reviewed export. Exit 0 no items marked review; 1 review queue emitted; 2 malformed input. An expired record stays review even if a future change is approved. The tool does not fetch data, check vulnerabilities, contact providers or perform upgrades.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
