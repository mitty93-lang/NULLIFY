# NULLIFY Indicator Feed Reconciler v0.1.0 (CY-14-02)

Merge local defensive indicator exports without contacting feed providers or indicator addresses. Python 3.10+, standard library.

```sh
python indicators.py --as-of 2026-12-12T12:00:00Z example-feed-a.json example-feed-b.json
```

Each file supplies `schema: "nullify.indicator-feed.v1"`, a unique opaque `source` ID, and an `indicators` array. Every record has `kind` (`domain`, `ip` or `sha256`), `value`, `observed_at` and `expires_at`. Times use UTC with second precision, as shown. Convert vendor exports to this schema. Do not put API keys or credentials in local exports.

The reconciler canonicalizes literal ASCII DNS names, IPv4 and IPv6 addresses, and SHA-256 hex strings. It merges exact duplicate evidence but preserves independent source windows. A source is active when observation time is at or before the cut-off and expiry is strictly after it. Each indicator is active if at least one source record is active. Expired and future records stay visible in the report. Output is deterministic across feed ordering.

Exit 0 means reconciliation succeeded, even if no indicators are active. Exit 2 means invalid input and no partial report. Output is JSON; attribution and errors go to stderr. Limits: 16 feeds, 4 MiB per feed and 20,000 combined records. This tool does not resolve addresses, confirm maliciousness, automate blocking, or enforce forwarding rules.

Run `python -m unittest -v` to test, or `python package.py` to rebuild. [License](LICENSE) · [Attribution](NOTICE).

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
