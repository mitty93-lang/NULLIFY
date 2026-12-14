# UpdateTrail v0.1.0

## About
Turn saved device-update observations into a chronological support handoff. Compare the reported starting and target builds with a separately maintained release map for the exact device variant. The output separates download failures, installation failures and transitions that do not match that map. Users can review and reproduce the rules in the public package.

## Quick start
Unzip and run `python updatetrail.py example.json` with Python 3.9+. The sample records a successful update from buildA to buildB, a failed buildC download, and a later unsupported transition. The last reference-consistent build stays buildB. Run `python tests.py` to verify the package.

## Prepare a support record
Provide UTF-8 JSON with baseline (opaque device ID to initial build), releases (from/to plus numeric from_order/to_order from a trusted list for the exact model and region), and events (attempt, device, time in UTC seconds, from, to, result). Use installed, download_failed, installation_failed or no_update. Count an installed event only after confirming the build through the device's supported interface. The tool reconciles recorded events; it does not access a device, inspect update bytes, change software, or determine why a download failed. Malformed or ambiguous input exits 2.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
