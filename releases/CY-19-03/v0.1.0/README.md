# DutyBridge v0.1.0

## About
Reconcile a co-managed SOC queue with staff coverage and receipt records before a shift handoff. Teams can distinguish unstaffed cases, overlapping duties, a previously accepted case whose receiving team changed, and late acknowledgments. It produces a review queue without sending notifications or assigning tickets.

## Quick start
Unzip and run `python dutybridge.py example.json` with Python 3.9+. The sample shows an unstaffed case, an overdue handoff and one case whose responsible shift changed. Run `python tests.py`.

## Connect CaseFold
Supply as_of, accept_minutes, cases (saved CaseFold CY-12-08 output), coverage (id, owner, team, start, end), and receipts (case, team, accepted). Timestamps use seconds and explicit offsets. Coverage spans include start, exclude end and map source owners to on-duty teams. The clock starts with the first alert. Multiple active blocks for the same receiving team do not conflict, but two different teams do. If a regenerated CaseFold case ID changes, reconcile the previous receipt before including it. No network or external action is performed.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
