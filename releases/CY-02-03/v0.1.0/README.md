# ContainReceipt v0.1.0

## About
Reconcile already-approved endpoint containment or release orders with saved status observations from a defensive response system. Investigators can distinguish an observed match, delayed evidence, a conflicting status and missing evidence without issuing commands. The package publishes inspectable matching rules and fixtures.

## Quick start
Unzip and run `python containreceipt.py example.json` with Python 3.9+. The sample accepts one quarantine observation, excludes a receipt from its superseded interval, and flags a recorded release that still appears quarantined. Run `python tests.py`.

## Prepare records
Supply as_of, maximum_delay_minutes, orders (order, endpoint, requested, desired, approved_by) and observations (receipt, order, endpoint, observed, state, evidence_sha256). Times use UTC seconds. Order states are quarantine/release; observations may also be unknown. A newer order for the same endpoint closes the earlier observation interval. Only the latest in-scope observation is compared with the order, and only identifier/digest references are preserved. The tool neither authenticates approvals nor contacts endpoints, changes containment or reads evidence contents.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
