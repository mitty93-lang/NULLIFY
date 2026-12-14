# CleanRoomReceipt v0.1.0

## About
Reconcile a recorded clean-room restore exercise against its approved restart waves. Recovery coordinators can check whether restores fit service targets, stayed behind earlier verified waves and produced traceable evidence. Public tests show how conflicting or incomplete receipts are handled.

## Quick start
Unzip and run `python cleanroomreceipt.py example.json` with Python 3.9+. The sample verifies the first wave, flags overlap and missed target in the second, and retains a held service. Run `python tests.py`.

## Prepare the exercise record
Supply plan (the saved RestartWaves CY-15-06 report), objectives (service and rto_seconds for measured exercise duration), and records (service, receipt, start, finish, outcome and evidence_sha256). Times use UTC seconds; outcome is verified, failed or aborted. Run actual restores and validate recovery artifacts through your established controlled process before recording verified. Keep evidence artifacts separately. The tool checks that previous whole waves have verified, not that every dependency finished successfully in a live system. It does not run a restore, alter systems or inspect evidence contents.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
