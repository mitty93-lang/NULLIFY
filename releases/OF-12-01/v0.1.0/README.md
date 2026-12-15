# ParserContinuity v0.1.0

Find out which expected log sources still have a recent, clean receipt for the right parser version before handing off a shift. ParserContinuity matches saved coverage receipts against your own list; it does not collect logs, run parsers, query servers, or certify absence of blind spots. A quiet source is explicit rather than counted as healthy.

Run `python parser_continuity.py example.json` from the extracted archive (Python 3.10+, no dependencies). The example is a demonstration fixture. For a real review, export aggregate counts from your approved reporting system and use opaque source IDs; raw logs are not needed.

The snapshot has an `as_of` UTC timestamp, `expected` rows (`source`, `revision`, `max_age_minutes`) and `receipt` rows (`source`, `revision`, `observed_at`, `seen`, `parsed`). One receipt per source represents the latest completed observation window. All timestamps use YYYY-MM-DDTHH:MM:SSZ. The limit is inclusive. Exits: 0 all healthy, 1 findings, 2 malformed input. JSON reports missing, unexpected, stale, wrong-revision, silent and failed-parser evidence; input errors never produce a green report.

Run `python tests.py` and `python workflow.py` to verify the package.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
