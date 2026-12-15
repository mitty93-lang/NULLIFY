# DrillScorecard v0.1.0

Score saved observations from a defensive tabletop exercise. The output shows each participant's weighted result and highlights missing observations or failed mandatory skills. A missing observation always yields incomplete even when the available results could meet the threshold. No exercise is run, no actions are triggered, and no attack scenario is transmitted.

Run `python drill_scorecard.py example.json` with Python 3.10+. Replace the demonstration data with your local export: `pass_percent` (0–100), `roles` maps IDs to skills (weight, mandatory), `participants` (id, role), and `assessments` (id, skill, passed, receipt). Use opaque identifiers and one observation per participant/skill. The report gives passed and total weights, preserving exact scoring without float rounding. Each role needs at least one skill.

Exit 0 all ready; 1 additional observation or coaching needed; 2 invalid data. Keep participant details and individual results private. Use a trainer to review underlying observations.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
