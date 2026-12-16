# MailCleanup v0.1.0

After the messaging team performs an approved phishing cleanup, reconcile saved action receipts against the approved mailbox/message scope. The report separates applied operations from later verification, identifies subsequent restores and holds receipts outside the authorization. It does not read inboxes, send messages, or execute cleanup.

Run `python MailCleanup.py approved.json accepted.json` with Python 3.10+. Use held.json to see how an item once verified and later restored returns to review, and how outside-scope work is held separately. The examples are fictional. Use opaque IDs and saved operator records, no email addresses, headers or message bodies. Receipt timestamps use UTC seconds; equal timestamps for the same mailbox/message are ambiguous and rejected. Exit 0 verified, 1 hold, 2 invalid input. Run `python workflow.py` from the extracted archive.

Initial offline incident cleanup reconciliation for OF-06-02; no claims of managed mail security or independent inbox verification. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
