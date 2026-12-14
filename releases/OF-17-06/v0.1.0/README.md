# CapsuleRoster

Reconcile saved embedded device enrollment with the required update policy and approved inventory. Run `python capsule_roster.py roster.json`; `python workflow.py` demonstrates the schema with a clean batch and a conflicting batch. Python 3.10+, no dependencies. Use opaque IDs and retained enrollment/verification references. Duplicate enrollment identities hold all affected rows. The report does not include identities or grant access. Exit 0 accepted, 1 review required, 2 invalid input. It does not provision, query, or claim cryptographic verification.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
