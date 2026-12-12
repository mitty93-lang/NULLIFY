# NULLIFY Device Health Gate v0.1.0 (CY-02-09)

Check device-management evidence against a local policy without contacting any endpoint or management service. Python 3.10+, standard library.

```sh
python device_health.py --policy example-policy.json --export example-export.json --as-of 2026-12-12T12:00:00Z
```

Map the fields in your management export to the included JSON format. The export is an array of records with a stable, case-sensitive `id`, UTC `observed_at` (or null), and a `controls` object. Use explicit JSON true, false or null for control values. Leave unknown fields absent or null; do not map strings or integers to booleans without confirming their source meaning. The supported controls are `disk_encrypted`, `secure_boot`, `endpoint_protection`, `firewall_enabled`, and `managed`. The policy selects mandatory controls and maximum evidence age in hours. Use opaque IDs if a report will be shared.

Compliant means every required control was reported true in a current record. Noncompliant means at least one required control was reported false in a current record. Needs evidence means there is no current record or it lacks a required observation, without an observed current failure. The report retains reported false values for stale records without treating them as current failures. It separates missing, stale and future timestamps. This gate evaluates the supplied fields; it does not independently attest device measurements.

Exit 0: all records compliant. Exit 1: completed report with noncompliance or missing evidence. Exit 2: invalid input; no partial report. JSON is written to stdout; errors and attribution go to stderr. Limits: 8 MiB per input and 25,000 devices. An empty export is rejected so it cannot pass a deployment gate.

Run qualification: `python -m unittest -v`. Rebuild the ZIP: `python package.py`. [License](LICENSE) · [Attribution](NOTICE).

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
