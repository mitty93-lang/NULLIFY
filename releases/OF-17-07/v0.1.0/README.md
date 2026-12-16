# DrillRelay v0.1.0

After an industrial incident tabletop, reconcile which teams handed off responsibility, which teams acknowledged it, and whether those acknowledgments came in time for the next team to act. The report assigns every broken step to the owner named in the exercise plan.

Run `python DrillRelay.py plan.json accepted.json` using Python 3.10 or newer. Relative elapsed minutes start at the facilitator's announced exercise start; equality meets the deadline. List predecessor handoffs before dependent handoffs. The example uses original fictional exercise records. Swap in held.json to see a late acceptance, the wrong accepting role, and a dependent handoff that started before clearance. Record a fresh exercise/retest and compare results against the independently approved plan. Exit 0 verified, 1 held, 2 invalid evidence.

Run `python workflow.py` in the extracted archive. No network or controller access, no facility changes, no real incident coordination. Initial offline implementation for OF-17-07. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
