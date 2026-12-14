# RecoveryBrief v0.1.0

## About
Create a recovery handoff that ties approved service restart waves, held services, and invoice evidence to a recorded coordination owner. Incident leads can review the package before sharing a selected report with authorized recovery or insurance contacts. Public source and tests expose the joins and exact accounting.

## Quick start
Unzip and run `python recoverybrief.py example.json` with Python 3.9+. The sample keeps archived service blocked, assigns two currencies independently to files, and lists one unattached invoice. Run `python tests.py`.

## Assemble the evidence
Provide restart as saved RestartWaves CY-15-06 output, costs as saved LossPacket CY-22-04 output, and coordination rows with service, owner, coordination_ref (opaque ID or null), and invoice_ids. Each invoice can be attached once to prevent duplicate cost totals. Carry evidence IDs rather than raw invoice or claim data. An unassigned invoice stays unassigned. Held services remain held; this program does not restart services, file claims, or contact any provider. Review what can be shared before forwarding the output.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
