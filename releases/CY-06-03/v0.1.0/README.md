# NULLIFY MailPolicy Lens v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-06-03, Domain and sender authentication (SPF, DKIM, DMARC).

## About

Mail administrators use DMARC policy records to tell receivers how a domain wants failed authentication handled. MailPolicy Lens reviews a single exported TXT value or a fleet inventory offline. It distinguishes duplicate records, invalid tags, legacy settings, test-mode preferences, and missing policy tags. Use the review queue to plan a configuration migration, review a proposed change before deploying it, or compare domain inventories. The original source and fixtures let other teams reproduce these checks without transmitting internal policy or report destinations.

## Quick start

Extract the release ZIP and use Python 3.10 or later:

```sh
python mailpolicy.py --txt single-example.txt
python mailpolicy.py --inventory inventory-example.json --require-clear
python -m unittest discover -v
```

The single record specifies reject for the queried domain and quarantine for existing subdomains if it is the organizational policy in force. The batch produces four rows and flags three for review: an ambiguous duplicate record set, obsolete settings and test mode, and a missing recommended policy. The batch writes its JSON before exiting 3 with the review flag.

## Inputs and interpretation

The single-record input is the decoded plain TXT value, without the DNS owner name, TTL, DNS directives, or presentation quotes. The batch accepts an object with a `policies` list. Each row has an opaque unique `id` and a `txt_records` list for one record set. A TXT record is either a decoded string or an array of its DNS string chunks in declared order; chunks concatenate without inserting spaces. Use an empty list when the export shows no records. Limits are 16 MiB per file, 20,000 policy rows, 64 records per set, and 8,192 decoded bytes per record.

Each JSON result records the declared preferences, any test-mode reduction, diagnostic flags, and counts of recognized reporting URI shapes. It omits the addresses themselves. The parser reports duplicate tag names rather than assuming which value a receiver would use. It identifies historical `pct`, `rf`, and `ri` fields without using them to interpret current policy. A missing `p` is a review issue; when the modern receiver branch would fall back to aggregate-reporting-only operation, the output labels that branch explicitly. URI checks cover common unquoted mailbox shapes and URI syntax, not proof that a receiver can deliver a report.

Exit 0 means the report was written. Exit 2 means malformed input. Exit 3 with `--require-clear` means the report was written and contains at least one review item. Supply complete records from a source you trust. The checks do not query DNS, perform policy discovery, verify SPF/DKIM traffic, authorize external report delivery, or predict receiver-specific handling. Organizational and subdomain comparisons are conditional on the supplied policy actually governing those names.

Reference: [RFC 9989 §§4.7–4.10 and IANA registry tables](https://www.rfc-editor.org/rfc/rfc9989.html). Original source and invented `.test` examples. No runtime dependencies beyond the Python standard library. License: LicenseRef-NULLIFY-Attribution-1.0.
