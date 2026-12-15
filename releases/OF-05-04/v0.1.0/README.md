# AppealDocket v0.1.0

Give your trust-and-safety team a review queue for account-abuse appeals. Catch overdue cases, reviews by the original decision maker, and reviews completed late. Reports use opaque IDs and never decide or submit an appeal.

Run `python appeal_docket.py example.json` with Python 3.10+. Replace the demonstration file with a saved JSON docket: `as_of` date, `appeal_days` (time allowed to review after appeal receipt), and `cases`. Each case gives `case`, `first_actor`, `decided`, `appealed` and `review`; the last two can be null. A review has `actor`, `date` and `result` (upheld/reversed/remanded). All dates use YYYY-MM-DD. Policy is calendar days, inclusive of the deadline. Review results before the receipt or after the reporting date are invalid.

Exit 0 means no review findings, 1 means review needed, and 2 means invalid input. The tool only sees supplied records; it does not decide merits, verify a reviewer identity, or connect to accounts.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
