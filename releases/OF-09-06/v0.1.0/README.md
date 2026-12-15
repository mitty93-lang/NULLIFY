# ReleaseSequence

Review saved build, approval and publication receipts with `python release_sequence.py saved.json`. Required checks: complete phases, strictly increasing UTC epoch seconds, one SHA-256 per release, and distinct builder and reviewer. Records must come from an approved source. `python workflow.py` demonstrates the exact schema. No package execution or publishing. Python 3.10+. Exit 0 established continuity, 1 holds, 2 malformed.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
