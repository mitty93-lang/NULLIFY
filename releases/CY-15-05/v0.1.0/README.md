# TransitWindow v0.1.0

## About
Build an evidence handoff from saved mail-gateway and network-metadata records. Investigators can find candidate matches that share a documented trace ID and fall within a measured time tolerance. Conflicts and reused records stay visible instead of being promoted to unique candidates. Public code and tests make the matching rules inspectable.

## Quick start
Unzip and run `python transitwindow.py example.json` with Python 3.9+. The sample shows one unique candidate at a 60-second offset, one ambiguous match and one unmatched event. Run `python tests.py` to verify the archive.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
