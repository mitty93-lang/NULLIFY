# DutyCoverage

Calculate SOC handover coverage from saved staffing intervals. `python duty_coverage.py review.json` unions overlapping records without double counting, and gives exact uncovered half-open minute intervals by role. `python workflow.py` shows the exact input and gap scenario. Use elapsed minutes from one common origin and opaque roles. It does not measure whether a person was actually available or contact anyone. Python 3.10+. Exit 0 fully covered, 1 gaps, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
