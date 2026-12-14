# CertTurnover

Run `python cert_turnover.py public-cert.pem 96bcec06264976f37460779acf28c5a7cfe8a3c0aae11a8ffcee05c0bddf08c6 --as-of 2026-12-14` with your actual expected SHA-256 fingerprint and an explicit calendar day. Exit 0 pinned and outside the renewal window, 1 issues, 2 invalid input. Python 3.10+ and OpenSSL 3.x. Only one non-secret PEM certificate is accepted; no private key, hostname verification, TLS probing, or CA trust decision. `python workflow.py` uses the system public ISRG Root X1 fixture, or pass its path as argument. Run `python tests.py` for unit checks.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
