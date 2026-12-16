# InventoryLink v0.1.0

When a release changes its software inventory, use InventoryLink to identify changed components, check that each has an owner, and catch removals that were not approved. It compares a saved previous inventory with a saved current inventory and records the exact input hashes in its JSON report.

Run `python InventoryLink.py prior.json current.json rules.json` with Python 3.10 or newer. Add `--csv` for a spreadsheet-friendly change list. The original examples use fictional software and two fictional release labels. Swap `rules.json` for `hold.json` to see an unassigned component and an unplanned removal. Approve changes through your own process, supply the revised rules and rerun. Exit 0 means ready, 1 means hold, 2 means invalid inputs.

Normalize your SBOM exports to the example schema before running; component IDs must be stable across releases while versions are separate. This process neither generates nor validates SPDX or CycloneDX SBOMs, fetches packages, scans targets, nor signs release records. It demonstrates initial release linking, inventory export and component ownership evidence for OF-09-01.

Run `python workflow.py` from the extracted archive. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
