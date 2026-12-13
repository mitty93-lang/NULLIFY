# NULLIFY SignalFerry v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. CY-12-12: Cross-tool schema and interoperability.

## About

SignalFerry converts a saved RFC 5424 syslog export into OpenTelemetry log JSON. Use it to retain timestamps, severity and structured data when moving a local export into an OTLP JSON workflow. It does not start a listener, connect to a collector or transmit records.

## Quick start

Extract the ZIP and use Python 3.10 or newer:

```sh
python signalferry.py example.log > converted.json
python -m unittest -v
```

The example converts three records into two resource groups. The first record retains its 123456 microseconds; the error with no recorded time has no timestamp property.

## Reference

Provide a UTF-8 file with one RFC 5424 protocol-version 1 record per line. LF and CRLF work. Pass `-` for standard input. Records may contain NILVALUE, adjacent structured-data blocks, escaped parameter values and offset timestamps. The parser does not consume RFC 3164 layouts, multiline records or transport framing. Limits: 20,000 records, 64 KiB per line and 32 MiB total.

Output is an OTLP JSON logs envelope grouped by first-observed hostname. Each group preserves input order. Facility and original severity codes remain in attributes; priority severity levels 0 through 7 map to OTLP numeric values 24, 23, 22, 17, 13, 10, 9 and 5. Timestamps are unsigned integer nanosecond strings. NILVALUE times are omitted; pre-epoch and exact Unix-zero times cannot represent a set timestamp in this tool. Output includes source log content and needs the same handling as the source export.

Exit 0 means every record converted. By default an invalid record rejects conversion with exit 2 and no JSON. `--on-error skip` emits valid records, reports rejected line numbers to stderr and exits 3. Structural input limits still reject the conversion. No collector deployment, transport authentication or timestamp synthesis is performed.

Original code and fictional inputs. Format references: [RFC 5424](https://www.rfc-editor.org/rfc/rfc5424.html), [OpenTelemetry Logs Data Model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) and [OTLP](https://opentelemetry.io/docs/specs/otlp/). License: LicenseRef-NULLIFY-Attribution-1.0.
