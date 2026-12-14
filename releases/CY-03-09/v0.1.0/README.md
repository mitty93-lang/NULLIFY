# ResolverRoster v0.1.0

## About
Compare saved endpoint DNS configuration records to a known-good resolver list. Support teams can identify overrides and missing evidence of encrypted DNS without querying devices, resolvers or networks. The public package includes inspectable source and reproducible tests.

## Quick start
Unzip and run `python resolverroster.py example.json` with Python 3.9+. The example accepts two equivalent approved addresses on alpha and identifies one override on beta. `python tests.py` exercises the package.

## Input and output
Supply approved IP literals and devices with id, servers, and encrypted_transport (observed, disabled, or unknown). IPv4-mapped IPv6 compares equal to native IPv4. DNS names, prefixes, ports and zone IDs are not input. The report preserves unapproved resolver addresses, so handle it as internal configuration evidence. This tool checks recorded configuration and does not test real transport. Exit 2 means invalid input.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
