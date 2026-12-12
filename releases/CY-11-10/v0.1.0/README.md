# NULLIFY Consent Ledger Replay v0.1.0

Recover the last recorded consent decision for each requested subject and purpose at a specified UTC cutoff. The receipts identify the event supporting each decision and hash both exact inputs.

```sh
python consent_replay.py example-ledger.jsonl --requests example-requests.json --as-of 2026-12-12T00:00:00Z
python -m unittest -q
```

Use case-sensitive opaque identifiers instead of personal details. The ledger is UTF-8 JSON Lines with exact fields `id`, `subject`, `purpose`, `at`, and `action`. Set `action` to `grant` or `withdraw`. Dates use whole seconds and a literal UTC `Z`. The requests JSON lists unique pairs, as in the example. Each input is limited to 8 MiB, with up to 50,000 distinct events and 20,000 requests.

`active` means the last qualifying event was a grant; `withdrawn` means it was a withdrawal; `no_record` means the ledger contains no event for that pair at or before the cutoff. A later grant does not overwrite a past receipt. The tool accepts unsorted exports, ignores exact repeats, and rejects conflicting event IDs or multiple events for one pair at the same instant. Fix ambiguity at the source; the tool does not guess an order. Invalid input exits 2 without JSON output.

The receipts describe a supplied event history. They do not prove who submitted the events, establish a legal basis, or change consent records. Use Python 3.10+; there are no external dependencies or network calls.

Catalogue: CY-11-10, Privacy engineering and consent operations. Design context: [NIST Privacy Framework 1.1](https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final). The fixtures are fictional; no external data or NIST material is redistributed.

Created by Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT). License: LicenseRef-NULLIFY-Attribution-1.0.
