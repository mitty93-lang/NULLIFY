# FileSeal v0.1.0

Protect one local file at rest with authenticated encryption. FileSeal
encrypts or decrypts one file you name, writes a new destination, and
never deletes or changes the original. There is no directory mode,
background operation, file discovery, or network access.

**Catalogue:** CY-11-05 — Encryption at rest, in transit and in use  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later and the Cryptography package.
Install dependencies into an isolated environment before running:

    python -m pip install -r requirements.txt
    python file_seal.py keygen my.key
    python file_seal.py seal my.key example.txt example.sealed
    python file_seal.py unseal my.key example.sealed restored.txt

The restored bytes match example.txt. FileSeal will not overwrite any
named output. Keep my.key private and separate from the encrypted file;
anyone possessing it can read or create valid tokens. Keep a secured
backup of the key. POSIX output mode starts at owner-only; on Windows,
use an access-controlled directory for keys and plaintext.

## Format and results

Uses [Cryptography Fernet](https://cryptography.io/en/latest/fernet/)
for confidentiality and authentication. This release covers local
files up to 16 MiB, not transport or live-memory encryption. Fernet
tokens include an unencrypted creation timestamp. Exit 1 means
authentication failed before creating a new output. Exit 2 means input
or file I/O failure. Use an ordinary regular file as input.

Run `python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
The dependency is separately licensed and not bundled.
