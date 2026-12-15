# RolloutTrust v0.1.0

Check a saved staging inventory against an owner-approved signed firmware rollout manifest. Find missing, unsigned, unexpected, stale or mismatched rollout evidence before handing off to authorized maintainers. This tool does not read or flash firmware, scan systems, run payloads, contact a vendor, or authenticate upstream inventory. It verifies the signed manifest and compares the supplied version and SHA-256 claims; original staging receipt authenticity remains outside this preview.

Requires Python 3.10+ and OpenSSL 3. Run `python workflow.py` for the reproducible synthetic exercise (ephemeral test key, no bundled secrets). For real use run `python rollout_trust.py approvals.json signature.bin public.pem inventory.json --public-key-sha256 INDEPENDENT_SHA --as-of YYYY-MM-DD`; add `--recheck later.json` for a strictly newer captured date. The workflow includes exact JSON field names. Accept only a public key pin provisioned separately by release owners and a separately verified inventory export. Omitting a signature or using the wrong key never passes. A pass does not prove firmware authenticity or successful installation. Exit 0 matches, 1 hold findings, 2 rejected input, untrusted signature or wrong rollout scope.

This augments the historical firmware inventory drift tool under OF-01-03. It is not a full firmware lifecycle management service. Reference: NIST SP 800-193 https://csrc.nist.gov/pubs/sp/800/193/final and OpenSSL digest verification https://docs.openssl.org/3.5/man1/openssl-dgst/ .

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE, NOTICE and AUTHORS.
