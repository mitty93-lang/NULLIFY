# NULLIFY Event Window Alert Runner v0.1.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Development assistance: Clueweld (ChatGPT). Catalogue objective CY-12-06.

Run declarative detections over a normalized local event export. For each rule and group, the runner emits an alert at the first threshold crossing inside a sliding window. The earlier Windows XML converter changes log format; this separate tool runs detections over event records adapted to the schema below.

```sh
python event_window.py example-rules.json example-events.jsonl > alerts.jsonl
python -m unittest -v
python package.py
```

Use Python 3.10+ and UTF-8. Supply a JSON rule array and JSONL events in non-decreasing UTC timestamp order. Each event has a unique `id`, a `ts` ending in Z (up to six fractional digits), and a `fields` object. Adapt other exports to this format first. A rule identifies an exact-match `field`, literal `equals`, a `group_by` field, a `threshold`, `window_seconds`, and a `severity`. Strings, safe-range integers and booleans match by type and value. Missing match or group fields do not create alerts.

Each window includes both endpoints. After enough older matching events fall out, a group can alert again. Outputs include rule ID, triggering and matched event IDs, severity and a hash of the group value. That hash is a stable join key, not anonymization. The sample generates two alerts for repeated backup connectivity failures. It does not act on an alert or run supplied code.

Caps: 128 rules, 50,000 events, 32 MiB input, 64 KiB per line, at most 250,000 buffered matches or alert references. Exit 0 emits JSONL; invalid input exits 2 without partial alert output. Attribution is written to stderr.

[License](LICENSE) · [Notices](NOTICE) · [Test evidence](TEST-RESULTS.txt)
