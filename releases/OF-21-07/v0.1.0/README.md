# WitnessMatrix v0.1.0

WitnessMatrix lets assurance teams check whether an interoperability requirement has enough independently reviewed passes across different implementation vendors. It uses recorded results, never connects to a product or executes external code.

Run `python witness_matrix.py example.json` (Python 3.10+, no dependencies). The fictional document report has two witnessed implementations. Run `python tests.py` to repeat the package checks.

Use one result per check/implementation pair and reuse stable organization IDs for implementations and reviewers. The comparison ignores organization ID case. Two products from one organization count once. An external reviewer can witness multiple vendors. A recorded failure remains visible even when enough other vendors pass. A missing, skipped or self-reviewed pass cannot meet the minimum. The report pins the input SHA-256; evidence IDs are references, not proof of the underlying records or legal independence. Exit 0 all witnessed, 1 unresolved/failed checks with report, 2 invalid input. This is an internal acceptance aid, not a certification decision.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
