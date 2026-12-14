# PostureRollup v0.1.0

Compare two saved SaaS posture snapshots with your approved control expectations. `python posture_rollup.py register.json` builds a queue by owner and classifies drift as new, persistent, or previously unobserved. It identifies recovered and unobserved controls separately. Use `python workflow.py` to see a representative input and run both outcomes. Exact boolean settings only; no text configuration, credentials, traffic or online remediation. Python 3.10+, standard library. Exit 0 compliant, 1 drift or missing evidence, 2 invalid input.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
