# BrowserDisposition

Check whether a managed browser rollout applies the approved allow, isolate or block disposition to each required cohort/category. Use `python browser_disposition.py batch.json`; see `python workflow.py` for the exact schema with fictional data. Evidence must match the proposed policy revision and minimum sample count. Use opaque labels: no URLs, content, accounts or simulated network traffic. Python 3.10+. Exit 0 accepted, 1 gaps, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
