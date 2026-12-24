# PolicyCadence

Run `python policy_cadence.py governance.json` to make a dated policy review queue, with independent approval and exact-revision evidence. Due dates use calendar months and clip to the last day of a shorter month. A date equal to review date remains due-today, not overdue. `python workflow.py` shows the full input and isolated examples. Python 3.10+. Exit 0 current or due today, 1 findings, 2 invalid. No scheduling, messages, external calls or legal determinations.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
