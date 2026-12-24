# ProcureWeave v0.1.0

## About
Build a transparent scorecard for evaluating security vendor evidence against your predeclared criteria. Procurement and cybersecurity reviewers can distinguish missing evidence from confirmed low scores, enforce mandatory controls, and see whether the comparison remains decisive with incomplete records. It does not contact vendors, handle spending or make the purchasing decision.

## Quick start
Unzip and run `python procureweave.py example.json` with Python 3.9+. The example shows two eligible offers; the strongest scored offer remains ahead even at the bottom of its 54–94 score band. An offer without mandatory evidence is blocked. Run `python tests.py`.

## Prepare and interpret
Define criteria before viewing offers: id, weight, minimum and required. Offer evidence rows have criterion, score (integer 0–100), and an opaque receipt ID. Missing scored criteria retain the full possible interval rather than handing their weight to reviewed criteria. The minimum is used as a gate for required rows. Output orders eligible offers by minimum score and reports how many eligible maxima each minimum strictly exceeds. Scores use exact fractions. Eligibility and order reflect only supplied evidence and criteria; no product capabilities or vendor claims are verified by this tool.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
