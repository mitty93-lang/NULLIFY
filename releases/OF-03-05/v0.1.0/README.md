# FilterDrift

Review managed DNS filtering against a predeclared maximum drop in blocked-event rate per category and cohort. Run `python filter_drift.py review.json` with Python 3.10+. `workflow.py` demonstrates the input and runs a fresh acceptance and failure. Counts must use comparable periods and denominator populations. Rates are block receipts per monitored requests, not proof of policy enforcement. No hostnames or individual events are read. Exit 0 meets thresholds, 1 findings, 2 invalid input.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
