# NULLIFY Backup Restore Evidence Verifier v0.1.0

CY-15-07: Hash the bytes of a restored local file and check the matching restore drill record against a retention and recency policy. The report distinguishes file integrity, recorded isolation, declared retention, and drill age. The tool doesn't modify the supplied file, access storage services, or extract an archive.

```
python restore_verify.py receipt-example.json restored-example.txt --as-of 2026-12-12
python -m unittest -v
```

Requires Python 3.10+, standard library. Provide the known original SHA-256, backup creation day, restore test day, retention expiration day, and a Boolean recording isolation. Use an explicit UTC review date. Defaults: drill within 90 days, at least 30 declared retention days remaining, and up to 32 GiB per file. Set `--max-drill-age`, `--min-retention`, and `--max-bytes` to your policy. Review one restored regular file per invocation; archive bytes are checked without extraction.

Exit 0 means file integrity and every supplied policy check passed. Exit 1 means a check failed. Exit 2 means input rejected. The receipt is an assertion, not authenticated proof that backup immutability or network isolation is enforced. Obtain a trusted digest and keep the restore workspace stable during verification.

The example is fictional. [CISA #StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide).

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
