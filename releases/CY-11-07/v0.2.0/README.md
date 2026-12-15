# ChainHorizon v0.2.0

Check a saved public TLS server certificate against an independently pinned trust bundle, the expected DNS name and a renewal deadline. Only the supplied trust anchors and optional untrusted intermediates are used. This extends the original CY-11-07 expiry inventory; it adds real chain and identity validation rather than trusting certificate metadata alone.

On Python 3.10+ with OpenSSL 3, run python workflow.py for synthetic ephemeral PKI checks. Use python chain_horizon.py roots.pem leaf.pem --intermediates chain.pem --trust-sha256 EXPECTED --dns service.example --as-of YYYY-MM-DDTHH:MM:SSZ --horizon-days 30 (omit intermediates when unused). Obtain the exact trust bundle hash independently. OpenSSL validates the expected hostname and TLS server purpose with its standard certificate name rules, which can accept a legacy CN where the library permits it. A SAN-only policy is not evaluated by this tool. Deadline checks concern the same chain and not any planned replacement. Exit 0 current and projected valid, 1 validation findings, 2 rejected input. No internet, endpoint connections, key handling, revocation, certificate transparency or trust-store changes.

Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE. Reference https://docs.openssl.org/3.5/man1/openssl-verify/ .
