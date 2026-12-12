# NULLIFY Trust Boundary Control Audit v0.1.0

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.** Development assistance: Clueweld (ChatGPT). Catalogue objective CY-08-09.

Review a declared application data-flow model before design approval. This offline CLI reports cross-zone flows that lack policy, flows with missing control evidence, and flows with every required reference recorded. It neither connects to a system nor verifies that the referenced controls are deployed.

```sh
python boundary_audit.py example-model.json
python -m unittest -v
python package.py
```

Python 3.10+; no external dependencies. The example returns 1: one crossing lacks a policy, another lacks a control. Exit 0 means no crossing gaps, 1 means at least one, and 2 means invalid input or an I/O error. The JSON report goes to stdout; attribution and errors go to stderr.

Input is a UTF-8 JSON object up to 8 MiB and 200,000 expanded flow/control bindings. See [example](example-model.json). Define `zones` and data `classes` as identifier lists. List `nodes` with `id` and `zone`, and `flows` with `id`, `from`, `to` and `class`. Each `policies` item has `from_zone`, `to_zone`, `class` and at least one `controls` entry. This is an exact directed tuple; add a separate policy for a return flow. Within-zone flows do not invoke boundary controls. Each `evidence` record binds a required `control` to a named `flow` with an `owner` and a `reference`. IDs are case-sensitive, 1–96 ASCII characters, and can contain letters, digits, periods, underscores, colons and hyphens. Use stable references to evidence kept in your own system. The report does not disclose evidence owners or reference IDs.

[License](LICENSE) · [Notices](NOTICE) · [Test results](TEST-RESULTS.txt)
