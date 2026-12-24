# NULLIFY Privacy and Compliance Calendar v0.1.0

OF-20-08: Produce a local programme status report, escalation queue, and importable iCalendar file from obligations and dates you provide. Open records escalate when overdue, due today, or within the configured window. Blocked records escalate even outside the window. Closed records require a receipt ID and stay out of calendar exports.

```
python obligations.py example-obligations.json --as-of 2026-12-12
python obligations.py example-obligations.json --as-of 2026-12-12 --format ics --calendar-id my-program > obligations.ics
python -m unittest -v
```

Requires Python 3.10+, standard library. Use the JSON example to supply an obligation ID, label, owner ID, due date, status and optional receipt ID. Use distinct `--calendar-id` values for separate programmes. The ICS uses all-day events and omits owners and receipts. Use non-sensitive titles if you intend to share or sync the calendar. The tool does not send notices, modify accounts, or determine which rules apply. Exit 0 writes output and exit 2 rejects invalid input.

The fixtures are fictional. [RFC 5545 iCalendar specification](https://www.rfc-editor.org/rfc/rfc5545.html).

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
