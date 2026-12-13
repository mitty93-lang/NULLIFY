# SecretHush v0.1.0

Review one local text file for likely embedded secrets before sharing it.
SecretHush reports line numbers and finding types without printing
credential values, matched text, hashes, or context. It checks no
credentials against any service.

**Catalogue:** CY-08-06 — Secrets detection and code hygiene  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python secret_hush.py example.txt

The sample contains two inert findings: a dummy API key assignment and a
private-key header without a key body. Findings exit 1 unless you pass
--report-only. Invalid input exits 2; a clean report exits 0.
Use - to read stdin. The program never searches directories.

## Coverage

Checks common private-key header forms and single-line assignments to
credential-like names in shell, dotenv, and simple configuration text.
Recognized environment lookup expressions and common placeholders are
skipped. This is a focused hygiene check, not a parser for every config
syntax or generator. Multi-line values, unknown names and encoded
material can be missed. Review findings manually and follow your team's
rotation procedure for confirmed exposures. No actual values are
printed; input and output storage remain your responsibility.
Limits: 32 MiB, 200,000 lines, and 65,536 bytes per line.

Public code lets reviewers inspect the match rules and verify that
the output stays redacted. Run `python tests.py`, verify SHA256SUMS,
and see LICENSE and NOTICE.
