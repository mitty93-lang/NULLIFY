# AttestAnchor v0.1.0

## About
Verify an already-collected signed device measurement against an independent local policy. Platform trust reviewers can check that the recorded device, one-time challenge, measurement, time window and exact signing bytes match what they expected. The result is a reproducible offline check, not a live connection or proof that the signer was generated in hardware.

## Quick start
Unzip and run `python attestanchor.py example-policy.json example-statement.json example-public.pem example-signature.hex` with Python 3.9+ and OpenSSL 3 on your PATH. The published demo checks use a fixed clock and return verified=true; the private test key is not included. Run `python tests.py` for tamper, pin, expiry and boundary checks.

## Prepare independent inputs
Pin SHA-256 of the exact trusted Ed25519 public PEM file before receiving the statement. Supply a device ID, current UTC time in seconds, your unused 32-byte lowercase hex challenge, expected 32-byte measurement digest and an age limit. Mark each production challenge consumed in your surrounding process; this offline verifier does not own a challenge store. Feed the exact signed UTF-8 JSON bytes and their detached 64-byte lowercase hex signature, with the supported four-field statement schema. A return code of 0 means policy and signature matched, 1 means the submission was rejected, and 2 means malformed input or unavailable tooling. Only a locally installed OpenSSL executable runs; the package neither provides the tool nor reaches devices, keys on other machines, or the network.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
