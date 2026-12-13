# NULLIFY Scam Report Receipt v0.1.0

Create a minimal handoff from structured consumer scam observations. The default receipt includes the date, channel, reported category and outcome, count of distinct link hosts, an evidence digest supplied by the reporter, and the exact input digest. It includes no message bodies, URLs, sender addresses, email headers or phone numbers.

```sh
python scam_receipt.py example-observations.json > receipt.json
python scam_receipt.py example-observations.json --include-domains > receipt-with-hosts.json
python -m unittest -q
```

Use the example schema. Allowed channels are email, sms, messaging and social. Categories are payment_request, credential_request, impersonation_reported, unexpected_link, unexpected_attachment and other. Outcomes are received_only, interaction_reported, loss_reported and unknown. Use opaque report IDs. Each record can include up to 16 supplied HTTP(S) URLs with standard ports and DNS hostnames. The tool parses these as text. It never follows them, preserves no path or query, and includes defanged hostnames only when requested. Review the receipt before sharing it. Retain originals locally; a digest alone does not authenticate a report.

Python 3.10+ standard library. One input file up to 2 MiB; 1 to 2,000 observations. Invalid input exits 2 without partial output or echoing raw records. The tool does not detect scams or submit reports. See the FTC's [phishing guidance](https://consumer.ftc.gov/articles/how-recognize-avoid-phishing-scams) for the consumer reporting context. The sample is fictional and includes no third-party material.

Catalogue: CY-23-05. Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT). License: LicenseRef-NULLIFY-Attribution-1.0.
