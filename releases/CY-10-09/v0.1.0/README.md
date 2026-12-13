# NULLIFY Cloud Event Timeline v0.1.0

Turn local structured CloudEvents 1.0 exports into a UTC chronology. The output copies only source, event ID, event type, normalized time and file-hash/record-number references. It does not emit payloads or extension fields. Keep the original exports in your authorized evidence store.

```sh
python cloud_timeline.py --format jsonl example-events.jsonl > timeline.json
python -m unittest -q
```

Use `--format json` for individual objects and JSON arrays, or `jsonl` for one event per nonempty line. Use the same format for all files in a command. Each file is limited to 4 MiB, with up to 16 files and 50,000 occurrences. A time must use an explicit RFC 3339 offset, up to nine fractional digits and no leap-second notation. Missing or null times go into a separate untimed list and never receive a guessed time. `source` and `id` form a case-sensitive identity. Identical structured copies merge and retain their original locations. Different content for one identity is an error, including differing decimal values or decimal spelling. Invalid inputs exit 2 without a partial timeline.

This is a metadata projection, not a full CloudEvents conformance validator, a collector or a detection engine. Exported metadata may identify systems even without payloads; handle the output according to its source sensitivity. Python 3.10+, standard library. Catalogue CY-10-09. [CloudEvents 1.0.2 specification](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md) informed the wire format. The sample is fictional and includes no upstream spec text or data.

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT). License: LicenseRef-NULLIFY-Attribution-1.0.
