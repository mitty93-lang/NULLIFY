# BoardQuestion v0.1.0

Turn approved material-risk records into a prioritized audit-committee question docket. Run `python board_question.py example.json` with Python 3.10+; `python tests.py` runs checks. Use opaque references. A response resolves the question only if approved and dated on or after the latest primary evidence. This uses calendar days, does not rank existing institutions, sends nothing and is not an audit opinion. Exit 0 no questions, 1 docket produced, 2 invalid inputs.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
