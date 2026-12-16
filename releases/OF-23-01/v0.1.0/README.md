# RecoveryEscort v0.1.0

Track an account recovery case after the owner has started the provider's official recovery process. The offline workflow distinguishes a request logged with support, provider confirmation, and a separate owner check. Provider confirmation alone never counts as restoration. A failed owner check routes back to a new provider ticket.

Run `python RecoveryEscort.py plan.json accepted.json` with Python 3.10+. Try held.json for an overdue owner check, or retry.json for a case that restored after a failed check. All samples are fictional. Use opaque IDs only, never passwords, recovery codes, contacts, or personally identifying account details. Events are ordered by UTC timestamps per account, and tickets must match across linked steps. Exit 0 restored according to recorded evidence, 1 follow up, 2 invalid data. Run `python workflow.py` from the extracted ZIP.

Initial OF-23-01 offline coordination. It does not log in, contact support, prove a person's identity or access recovery codes. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
