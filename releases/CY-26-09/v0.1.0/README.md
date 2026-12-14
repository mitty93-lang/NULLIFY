# ControlCatalog v0.1.0

## About
Turn an existing defensive architecture diagram review into a control traceability worksheet. Architects can apply a local control catalogue to declared data flows, distinguish missing evidence from failed or passing evidence, and preserve open design reviews. Public source makes the mapping rules reproducible.

## Quick start
Unzip and run `python controlcatalog.py example.json` with Python 3.9+. The sample maps two controls to one marked flow, records one pass and one missing receipt, and shows a second flow without assigned controls. Run `python controlcatalog.py example.json --format csv > matrix.csv` for the evidence matrix; use JSON for unmapped-flow and design-review lists. Run `python tests.py`.

## Connect your records
Supply design (saved BoundaryCanvas CY-20-02 JSON output), controls with control, owner, classes and boundary_only, and evidence with flow, control, status and receipt. Classes are public, internal or restricted. Status is pass, fail or not_tested. Use unique opaque receipt IDs and retain evidence separately. A control record does not resolve a design flag. The output is an offline traceability view, not implementation or certification. CSV escapes leading spreadsheet formula markers in identifiers.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
