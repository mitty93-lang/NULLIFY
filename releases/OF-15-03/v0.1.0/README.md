# MailCaseReplay

Build a saved response timeline per affected mailbox from evidence receipts. Run `python mail_case_replay.py case.json`; the built-in `python workflow.py` shows the input schema and clean/failing cases. Mailbox IDs and evidence receipts must be opaque, not addresses or message content. Event seconds are UTC epoch values; use distinct seconds for ordered required phases. A second evidence record for the same mailbox and phase is rejected as ambiguous. Exit 0 validated, 1 unresolved, 2 invalid. No mailbox, financial, messaging, or account actions. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
