# ReviewClosure

Run `python review_closure.py review.json` on a saved access review campaign. A scoped keep requires an independent reviewer and a current expiry; removal requires a recorded completed disposition. The tool takes no action on accounts and reads opaque saved records only. See `python workflow.py` for the schema and working examples. Exit 0 closed, 1 pending, 2 malformed. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
