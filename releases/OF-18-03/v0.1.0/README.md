# PolicyRegression v0.1.0

Compare saved AI access-policy decisions for two version-pinned releases against the same independently labeled case suite. The report groups errors, identifies regressions and missing pairs, and assigns each failure to the case owner. An unauthorized allow decision blocks qualification, even if it was already present in the baseline. A reported pass means no regressions, missing pairs or unauthorized allows; persistent incorrect blocks can still appear in the review queue.

Run `python PolicyRegression.py oracle.json baseline.json accepted.json` under Python 3.10+. The examples are original fictional labels, no prompts, production data or account identifiers. Use held.json to see a regression and a missing observation. Gather a fresh candidate export using the same case definitions and rerun. Exit 0 pass, 1 hold, 2 invalid data. Run `python workflow.py` from clean extraction.

Initial offline result analysis for OF-18-03. Does not execute models, make access decisions, enforce permissions or automate attacks. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
