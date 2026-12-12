# NULLIFY Media Sanitization Record Check v0.1.0

Catalogue CY-11-15. Created under the NULLIFY initiative by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Automated engineering assistance: Clueweld (ChatGPT).

This offline Python 3.10+ CLI cross-checks an expected media ID inventory against local sanitization records. It reports missing records, unexpected media, absent verification fields, and pending or failed verification. It reads only the supplied JSON ledger. It does not access, wipe, or verify a storage device.

    python media_review.py example.json
    python -m unittest -v
    python package.py

Use an object with arrays "assets" (media ID strings) and "records" (objects with asset_id, method, performed_on, operator, verifier, verification_reference, verification_result and disposition). Supported method names are clear, purge, and destroy. Dates use YYYY-MM-DD. Verification results are pass, fail, or pending. Duplicate media IDs and duplicate records are rejected. Invalid inputs exit 2. Completed review outputs JSON; attribution and errors go to stderr. The result checks record completeness, not the adequacy of a sanitization method for a device. Report output contains media IDs.

Reference: [NIST SP 800-88 Rev. 2, Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final). License: LicenseRef-NULLIFY-Attribution-1.0; see LICENSE and NOTICE.
