# SurgeWindow v0.1.0

SurgeWindow shows when a security operations team would fall below the staffing promised in a surge-support plan. It compares approved role and activation requirements with saved availability windows, then lists the exact coverage gaps without including staff identifiers.

## Use it
Run `python surge_window.py example.json` using Python 3.10+. No dependencies or services. The bundled fictional plan finds a two-hour gap: only one of the two required analysts can activate within 30 minutes. `python tests.py` exercises the extracted package.

Use UTC, minute precision, and half-open availability windows. An activation commitment equal to the policy limit counts. Overlapping entries for one staff ID contribute only one person. Assign each person to one role in a given review; cross-role assignment is rejected so reports never promise the same person simultaneously. The report hashes the original input for later reproduction; keep the original roster and assignments private. The output tests declared availability and commitment, not actual responder arrival, and sends no pages, notifications or commands.

Exit 0 all roles covered, 1 a gap was found and the JSON report is available, 2 input error with no report.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
