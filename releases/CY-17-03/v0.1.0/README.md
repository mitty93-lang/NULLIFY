# MaintenanceProof v0.1.0

## About
Reconcile saved industrial support-session records with approved maintenance permits. An OT security lead can review sessions outside their permitted window, operating cell or vendor, along with missing recording evidence and overlap. Public source and tests make the rule application inspectable.

## Quick start
Unzip and run `python maintenanceproof.py example.json` with Python 3.9+. The sample identifies two overlapping sessions, one extending past its approval and missing recording evidence. Run `python tests.py` to verify.

## Prepare exports
Supply permits with id, vendor, cell, start, end and approval (approved, pending or withdrawn). Supply sessions with id, permit, vendor, cell, start, end, and recorded boolean indicating independently documented recording. Use UTC timestamps with seconds and opaque identifiers. Adjacent sessions are not overlapping. This is an offline reconciliation, not remote access, segmentation enforcement, or review of recording contents. Invalid data returns exit 2.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
