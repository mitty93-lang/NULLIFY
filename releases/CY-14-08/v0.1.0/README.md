# PatchLink v0.1.0

## About
Connect revised defensive supply-chain notices to components already listed in an internal deployment export. Patch coordinators can assign affected versions to owners, distinguish incomplete inventory, and avoid applying an old affected-version list to a newly revised bulletin. Public source explains the exact matching rules.

## Quick start
Unzip and run `python patchlink.py example.json` with Python 3.9+. The example yields one affected deployment, one unknown version, and a withdrawn notice that yields no action. Run `python tests.py` for verification.

## Prepare the records
Use bulletins as saved BulletinQueue CY-14-01 output, mappings with publisher, notice, revision, component, affected_versions and opaque remedy_ref, and deployments with deployment, component, version (or null) and owner. Supply only authoritative defensive affected-version lists for versions actually relevant to your inventory. Identifiers and versions are exact, not ranges. No match is not proof of safety. The tool never discovers hosts, fetches code, executes anything from a bulletin, or applies patches.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
