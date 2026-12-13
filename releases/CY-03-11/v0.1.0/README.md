# PcapReceipt v0.1.0

Get a traffic-volume receipt from an existing capture without reporting
addresses or reading payload content into the output. PcapReceipt counts
records and bytes, reports the amount truncated by the capture, and flags
backward timestamp steps. It never opens a live interface.

**Catalogue:** CY-03-11 — Network packet capture and visibility  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run on a local file:

    python pcap_receipt.py authorized-capture.pcap --bucket-seconds 60

Use the bundled encoded sample by creating a new local file:

    python -c "import base64,pathlib; pathlib.Path('sample.pcap').write_bytes(base64.b64decode(pathlib.Path('example.pcap.b64').read_bytes()))"
    python pcap_receipt.py sample.pcap

The sample reports 3 packets, 6 captured bytes and one clipped packet.
Use a new working folder to avoid overwriting an existing sample.pcap.
Exit 0 means valid output and exit 2 means invalid or unsupported data.
Use - as filename to accept a binary stream.

## Inputs and report

Supports classic PCAP 2.4 (little or big endian, microsecond or nanosecond
precision), not PCAPNG. Buckets use epoch-aligned UNIX seconds. Earliest and
latest report [whole seconds, fractional units]. Captured and original
lengths come from record headers; a shorter captured length counts as
clipped. A partial file or invalid recorded length is an error. Binary
payload is streamed past, never interpreted or emitted. Limits: 500,000
packets, 256 MiB captured bytes and at most 16 MiB declared snap length.

Use it to validate an authorized capture handoff or summarize a time slice.
The file format follows the [IETF PCAP format reference](https://www.ietf.org/archive/id/draft-ietf-opsawg-pcap-07.html).
Public code makes the accounting independently reviewable. Run
`python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
