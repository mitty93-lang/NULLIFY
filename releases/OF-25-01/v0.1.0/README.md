# BoundaryDocket v0.1.0

BoundaryDocket tells a government cloud review team which controls have current evidence for the exact service and authorization boundary under review. Shared controls require references from both owner sides. An inherited reference for a different service or boundary never counts, even if it names the same control.

## Run
`python boundary_docket.py example.json` (Python 3.10+, no dependencies). The fictional example illustrates one shared control. `python tests.py` verifies the extracted package.

Copy approved reference metadata into the example schema. Use one confirmed authorization boundary, a dated review snapshot, and explicit per-control agency, provider, or shared responsibility. Source evidence should remain in the authorized vault. The output lists evidence references and their record issues; it checks format and dates but does not fetch, authenticate, or certify the evidence. Exit 0: evidence ready for human review; 1: holds remain; 2: invalid input.

The distinction between inherited controls and customer responsibilities follows the [FedRAMP agency kickoff and debrief guidance](https://www.fedramp.gov/resources/templates/FedRAMP-Agency-Authorization-Kickoff-SAR-Debrief-Guidance.pdf#page=18). This is a local readiness aid, not a FedRAMP assessment, certification, or authorization decision.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
