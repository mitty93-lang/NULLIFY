# ExposureRollup v0.1.0

Produce a recurring owner-routed exposure report from two saved vulnerability inventory exports. An issue that disappears from a complete export is marked not observed; if the newer export failed or omitted that asset, the issue is marked coverage gap. A finding seen on an asset without prior complete coverage is first observed, not newly introduced. The report does not certify fixes.

Run `python ExposureRollup.py scope.json prior.json current.json` using Python 3.10+. Use held.json in place of current.json to see missing and failed coverage. The examples use original fictional asset and finding identifiers; no addresses, exploits, or real target information. Normalize authorized assessment exports to the example format and supply scope ownership independently. Exit 0 complete current coverage, not an absence of findings; 1 coverage gaps; 2 invalid evidence. Run `python workflow.py` from the extracted archive.

Initial offline recurring reporting for OF-13-01. It does not scan, contact targets, prioritize exploitation, or close tickets. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
