# NULLIFY Control Maturity Progression v0.1.0

Compare consecutive cybersecurity program snapshots. The output distinguishes improved, declined and unchanged controls from unrated observations or scope changes. It includes a 5×5 transition matrix and the actual comparable denominator for each interval.

```sh
python maturity_progress.py example-snapshots.json > progression.json
python maturity_progress.py example-snapshots.json --format csv > review.csv
python -m unittest -q
```

Provide two to 24 dated snapshots under one stable internal scale ID. Each has up to 5,000 control rows. Use levels 0 through 4 only for evidence-backed ratings; a missing rating uses null. Omit a control from a snapshot only when it is outside that snapshot's scope. Zero is a measured level, not an indication of missing data. Evidence and control fields take opaque IDs, not private evidence content. The JSON carries the original input's digest and keeps scope, rated and comparable denominators separate. The CSV contains the per-control review rows including both evidence references. When no controls are comparable, there is no improvement rate.

The tool applies your supplied internal ratings. It does not assign maturity levels, implement NIST Tiers, certify a program or evaluate evidence truth. Offline Python 3.10+, one regular file up to 4 MiB. Catalogue CY-20-09. [NIST SP 1301](https://csrc.nist.gov/pubs/sp/1301/final) provides background on comparing organizational profiles. No NIST source material or real audit evidence is bundled.

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT). License: LicenseRef-NULLIFY-Attribution-1.0.
