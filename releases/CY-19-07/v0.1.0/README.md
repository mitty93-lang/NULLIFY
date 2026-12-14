# ExitHandoff v0.1.0

## About
Prepare a managed identity offboarding handoff by joining approved departure references, saved grants, application ownership and observed removal receipts. Teams can see privileged work first, separate missing receipts from access still observed, and avoid treating a removal recorded before the departure as closure. This is an offline handoff, not a revocation tool.

## Quick start
Unzip and run `python exithandoff.py example.json` with Python 3.9+. The sample shows one removal recorded by its deadline, one overdue item with no usable evidence and one app without a responsible owner. Run `python tests.py`.

## Prepare the exports
Supply as_of; owners with app, owner, limit_minutes; departures with person, offboarding and record; assignments with person, app, grant, effect (privileged or standard); and receipts with person, app, grant, receipt, observed and state (present, removed or unknown). Use opaque internal IDs and UTC seconds. The latest observation at or after offboarding supplies the review state. Grants outside supplied departures are not processed. The tool neither reads personal names nor contacts apps, changes access or sends messages.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
