# AssurancePanel v0.1.0

Assemble an offline security product evaluation from a preapproved methodology and saved reviewer references. Each control specifies a method and minimum independent passes. A reviewer sharing the producer ID does not qualify, and disagreement holds the release rather than disappearing into an aggregate score.

Run `python AssurancePanel.py methodology.json accepted.json` under Python 3.10+. Use held.json to see disagreement and self-review exclusions. The examples are fictional. Keep original evidence separately whenever possible and use opaque references. The output publishes only test disposition and counts; the command sends nothing. Resolve conflicts with independently gathered results before rerunning. Exit 0 verified against this methodology, 1 hold, 2 invalid data. Run `python workflow.py` in the extracted archive.

Initial offline reporting for OF-21-01. Different reviewer IDs are a declared independence condition, not identity authentication or third-party certification. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
