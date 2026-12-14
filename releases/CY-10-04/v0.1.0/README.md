# EntitlementWindow v0.1.0

## About
Find cloud grants that warrant a manual dormancy review without confusing absent logs with unused access. Platform identity teams can join their grant and usage exports to CloudRoster, keep protected grants out of automated proposals, and confirm account coverage. The public package shows the exact eligibility rules.

## Quick start
Unzip and run `python entitlementwindow.py example.json` with Python 3.9+. The sample separates one dormancy candidate, one protected grant, one observed use and one incomplete account export. Run `python tests.py` to verify.

## Connect evidence
Supply as_of, days, cloud (saved CloudRoster CY-10-14 output), windows and grants. Each window records provider, account, start, end and complete. A grant records provider, account, grant, principal, role, assigned, last_used (or null), and protected. Dates are inclusive and use YYYY-MM-DD. A candidate requires an account that is not missing or unregistered, a complete usage export spanning the full date interval, and a grant present from the start with no use recorded in that interval. Use protected for emergency or dependency-sensitive grants. The program does not expand roles, infer effective policy or revoke access; review dependencies before changes.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
