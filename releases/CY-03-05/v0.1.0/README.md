# NULLIFY Segmentation Policy Comparator v0.1.0 (CY-03-05)

Compare a reviewed baseline with effective zone permissions from a configuration export. The result lists unexpected permits and approved permits absent from the export. Nothing is applied to a device or sent over a network.

```sh
python segmentation.py --approved example-approved.json --export example-export.json
```

Python 3.10+; no third-party packages. Both inputs use `nullify.zone-permissions.v1` and an `effective_allows` array. Each row specifies a literal source zone, destination zone, protocol (`tcp` or `udp`), and inclusive `ports` range. To specify one port, repeat it at both ends. Zone names are case-sensitive. Direction and transport protocol are evaluated independently. Reordered, overlapping, adjacent or duplicate ranges describe the same permission set as their union.

Populate these files from a reviewed source that already resolves rule precedence, inherited defaults, address-to-zone mappings, and policy context. This comparator does not parse raw firewall configurations, resolve rule order or NAT, infer connection state, or test reachability. An empty array represents an explicitly empty effective permission set, never an extraction failure. Do not use an incomplete export as evidence that a policy is deployed correctly. Compare only equivalent scope and direction on both inputs.

Exit 0 means the supplied permission sets match; 1 means the JSON report lists drift; 2 means invalid input with no partial report. Stdout is JSON, stderr carries attribution and errors. Inputs are limited to 8 MiB and 25,000 records each.

Run `python -m unittest -v` for tests and `python package.py` to rebuild the archive. [License](LICENSE) · [Attribution](NOTICE).

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
