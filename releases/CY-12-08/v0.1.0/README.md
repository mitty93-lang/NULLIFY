# CaseFold v0.1.0

## About
Turn repeated normalized alerts into bounded, reviewable SOC cases with ownership and original alert IDs. Teams can connect saved alert exports to an asset owner registry and retain an exact path back to every observation. The program analyzes metadata offline without contacting systems or running alert payloads.

## Quick start
Unzip and run `python casefold.py example.json` with Python 3.9+. Four alerts become three cases; the highest-severity unowned case appears first. Run `python tests.py` to verify.

## Inputs and outputs
Supply alerts with opaque id, asset, rule, severity (0–4) and UTC time (seconds and Z), owners mapping asset IDs to responsible IDs, and window_minutes (1–1,440). Grouping requires the same asset and rule. New alerts cannot extend an existing group's first-alert time window. The case ID is the first alert ID; sort order is severity then time then case ID. Invalid inputs exit 2.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
