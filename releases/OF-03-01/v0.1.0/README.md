# SegmentChange v0.1.0

Review a completed firewall or segmentation change using a saved change record and independent availability and isolation observations. Bind the results to the actual revision and change window. A rollback cannot inherit passes from the abandoned revision. The tool evaluates abstract check IDs and recorded outcomes; it never parses firewall rules or accesses the network.

Run `python SegmentChange.py approved.json accepted.json` with Python 3.10+. Try held.json for a rollback with a degradation and missing revision-matched isolation evidence. The examples are fictional. Use opaque change references instead of device addresses, credentials or rule internals. Record current reviewer observations under your standard change process and rerun. Exit 0 verified, 1 hold, 2 invalid input. Run `python workflow.py` from the extracted ZIP.

Initial offline change and availability evidence reconciliation for OF-03-01. It does not manage a firewall, conduct tests on targets, or authenticate underlying approvals. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
