# TrainingReceipt v0.1.0

## About
Reconcile security awareness course results against the actual SeatWeave training roster. Coordinators can see who passed on time, who needs a new seat, and which results refer to the wrong session. The package publishes the matching rules and reproducible examples.

## Quick start
Unzip and run `python trainingreceipt.py example.json` with Python 3.9+. The sample shows a timely pass, an overdue learner and an unscheduled seat, and flags a result for the wrong session. Run `python tests.py`.

## Prepare the records
Supply as_of, roster (saved SeatWeave CY-20-11 output), due dates keyed by session, and completions with id, person, session, completed, result (passed, attended, failed). Use date strings YYYY-MM-DD and opaque participant IDs. Submit a single authoritative result per assigned learner/session after consolidating any retakes. Attendance alone is not a passing result. The tool does not contact learners, change the roster or issue credentials.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
