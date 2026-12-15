# SealMatch

Verify an artifact against both an approved SHA-256 digest and a detached OpenSSL SHA-256 signature. Run `python seal_match.py artifact.bin detached.sig approved-public.pem expected_digest` using Python 3.10+ and OpenSSL 3.x; use a separately trusted digest and PEM public key. Only SHA-256 RSA/ECDSA signing formats supported by `openssl dgst` are in scope. Does not establish signer identity, execute the package, send data, or sign anything. `python workflow.py` creates a disposable ECDSA fixture and runs both clean and tampered cases. Exit 0 verified, 1 mismatch, 2 malformed input/tools unavailable.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
