# DepOrigin

Validate release dependency evidence against an approved, complete name/version/SHA-256 inventory. `python dep_origin.py plan.json` (Python 3.10+) finds untracked, missing, repinned or wrong-source records. It does not download or inspect packages; digests and origins are drawn from saved, trusted evidence. Use opaque identifiers. Exit 0 accepted, 1 held, 2 invalid. Run `python workflow.py` for an isolated example and `python tests.py` for tests.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
