# FeedGrid v0.1.0

## About
Find expected hourly telemetry partitions missing from saved delivery receipts. Managed SIEM operators can use the exact gap list to prioritize backfill. Source and tests are public.

## Quick start
Run `python feedgrid.py example.json` after unpacking, using Python 3.9+. The sample shows one observed partition and a missing 01:00 UTC hour.

## Input and output
Set a UTC start hour, window length (1–744 hours), up to 200 feeds, and received pairs of feed ID and UTC hour. Duplicate or out-of-window receipts are errors. Output lists observed counts and missing UTC hours per feed. A receipt does not establish event completeness.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
