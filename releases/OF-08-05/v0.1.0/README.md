# VersionRetest

`python version_retest.py assessment.json` reviews saved mobile-build controls using opaque build and test IDs. Each scoped build/control needs passing retest evidence after its declared remediation epoch. It does not execute an app, connect to a device, or discover security problems. `python workflow.py` generates the full schema and worked examples. Python 3.10+. Exit 0 clear, 1 findings, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
