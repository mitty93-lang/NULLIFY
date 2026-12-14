# ClassAdmission

Verify that a network admission rollout treated approved device classes correctly. Run `python class_admission.py rollout.json`. Only saved metadata and approved policy are read. Each row has an opaque device ID and assigned class; a receipt has the same device ID, exact policy revision and recorded decision. The workflow creates a demonstrative valid and failing dataset: `python workflow.py`. Exit 0 clear, 1 holds, 2 malformed. Python 3.10+. No device enrollment, live classification, credentials or infrastructure changes.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
