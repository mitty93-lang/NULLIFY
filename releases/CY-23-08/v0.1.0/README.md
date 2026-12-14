# DeskGuard v0.1.0

## About
Create a single handoff for a small-business help desk and finance team from vendor-change reviews and account recovery records. If the team has documented a relationship, the report groups the two workflows. It never infers that a payment request and an account case are connected. Public source and tests make that rule inspectable.

## Quick start
Unzip and run `python deskguard.py example.json` with Python 3.9+. The example produces one combined case, one unlinked payment review and the next account recovery step. Run `python tests.py` for verification.

## Connect the tools
Save the output of VendorCallback CY-06-04 as payments and of AccountSteps CY-23-09 as restorations inside a UTF-8 JSON export. Add links as an array of request and case IDs only where your team documented a connection. Use an empty links array for independent review. Closed recovery cases are retained when a linked payment question remains open. Requests that did not raise any payment signal do not appear. This tool sends no emails, moves no funds, and does not access accounts. It creates a review handoff and leaves payment decisions to your normal controls.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
