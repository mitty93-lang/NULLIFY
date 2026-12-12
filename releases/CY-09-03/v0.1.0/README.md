# NULLIFY Signed Artifact Receipt Verify v0.1.0 (CY-09-03)

Verify an exact detached JSON receipt with a release owner's public key, then check the named local artifact's byte count and SHA-256. The verifier makes no network calls and never executes the artifact.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Requires Python 3.10+ and a trusted OpenSSL 3.x executable on PATH. Tested with RSA and SHA-256 via [OpenSSL dgst](https://docs.openssl.org/3.5/man1/openssl-dgst/). Obtain your publisher's public key through a separate trusted channel. A key supplied only with the download cannot establish its origin.

Run with the local artifact, exact receipt bytes, raw detached signature, and a PEM public key:

```
python receipt_verify.py artifact.zip receipt.json receipt.sig publisher-public.pem
```

Use the bundled inert sample to try the entry point. The sample public key is for this fixture only. The sample signature ships as base64 text; convert it to raw bytes first:

```
python -c "import base64,pathlib; p=pathlib.Path; p('sample.sig').write_bytes(base64.b64decode(p('sample-signature.b64').read_bytes()))"
python receipt_verify.py sample.txt sample-receipt.json sample.sig sample-public.pem
python -m unittest -v
```

The exact signed UTF-8 JSON bytes must contain four fields: `schema` set to `nullify.artifact-receipt.v1`, `name` as an ASCII basename, integer `size` in bytes, and `sha256` as 64 lowercase hex characters. Do not reformat a receipt after signing it. A successful result verifies against the provided public key; it does not check key revocation.

Exit 0: receipt and artifact verified. Exit 1: verification did not match. Exit 2: invalid input or runtime error. JSON results go to stdout; attribution and errors go to stderr.
