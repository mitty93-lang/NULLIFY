# SuccessionDesk v0.1.0

SuccessionDesk tells an incoming security leader which active decisions are ready to transfer and which lack confirmation, have the wrong receiving owner, or are overdue. It reads saved records only; it does not appoint anyone, send messages or apply changes.

Run `python succession_desk.py example.json` under Python 3.10+. The fictional register has an accepted active revision followed by a draft; the draft cannot replace the approved record. Run `python tests.py` to repeat package verification. No external dependencies.

Use unique decision/revision pairs, monotonically ordered revision dates and opaque references to approved evidence. Enter open or closed only for an approved revision; otherwise use draft. A receipt must name the exact revision and successor. A due date equal to the review date is not late. A draft-only ID triggers review. Completed or closed decisions remain in the original input for audit. The tool does not validate signatures or substantively judge the decisions. Exit 0 ready, 1 review items or drafts remain, 2 invalid input without an output report.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
