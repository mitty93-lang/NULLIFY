# PeripheralRoster v0.1.0

## About
Compare offline peripheral inventory observations with zone-specific hardware rules. Endpoint operations can review device families, exceptions and incomplete records before updating real peripheral-control policy. The public package provides repeatable examples and tests.

## Quick start
Unzip and run `python peripheralroster.py example.json` with Python 3.9+. The sample yields one allowed observation, one denied and one sent for review because its serial identity is missing.

## Input and output
Supply rules with vid, pid, serial (opaque inventory ID or null for family), zone and decision. Observations have host, record, vid, pid, serial and zone. VID/PID are four-digit hexadecimal IDs normalized case-insensitively. Any matching deny takes priority; a family allow without an observed serial produces review. The output never prints the serial; opaque host and observation IDs are included for follow-up. This is an inventory reconciliation, not hardware enforcement or evidence of device authenticity. Run `python tests.py` to verify.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
