# CovenantReview

Reconcile declared third-party security control requirements with saved evidence and explicit dated exceptions. `python covenant_review.py assessment.json` produces an owner review queue; `python workflow.py` generates the full schema and success/failure demonstrations. Use dates and opaque references, not contract text or credentials. Only a failed, fresh receipt can be excepted, and only when the requirement permits it. Exit 0 reconciled, 1 holds, 2 malformed. No contract conclusions, signing or external calls. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
