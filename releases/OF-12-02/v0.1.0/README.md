# FeedAccept v0.1.0

Check saved source onboarding evidence after an integration: `python feed_accept.py receipt.json`. Each primary intake source needs a minimum number of distinct valid event receipts in every complete UTC bucket from start (inclusive) to end (exclusive). The report contains counts and gap intervals, never event IDs or payloads. Use a pinned export with opaque source IDs. `python workflow.py` runs both clean and incomplete cases; the script shows the input schema. `python tests.py` runs unit checks. Python 3.10+. Exit 0 coverage met; 1 incomplete coverage or duplicate/out-of-range evidence; 2 invalid input. No queries or network access.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
