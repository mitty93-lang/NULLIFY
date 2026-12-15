# IdentityCutover

Check saved workload-identity cutover evidence and deadline for retiring the old identity. Run `python identity_cutover.py review.json`; `python workflow.py` demonstrates the exact format. Use only opaque workload and evidence IDs, UTC calendar dates, and documented maximum lifetime in seconds. No tokens or account access. Python 3.10+. Exit 0 all clear, 1 held, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
