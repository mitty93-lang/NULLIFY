# SenderRoster

Check authorized sender inventory and saved test receipts for an email authentication rollout. `python sender_roster.py rollout.json` requires the exact revision and recorded success from each required test for every authorized sender. It reports any unapproved sender or test row. Inputs contain opaque labels, never domains, addresses or messages. `python workflow.py` generates the format and test cases. No mail or DNS requests. Python 3.10+. Exit 0 ready, 1 holds, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
