# PatchCloseout

Run `python patch_closeout.py batch.json` to reconcile approved patch windows with saved outcomes. Successful patches require the target version and passing postcheck. A failed patch needs a confirmed timely rollback to the original version. `python workflow.py` demonstrates the schema and isolated outcomes; `python tests.py` runs unit tests. Times are UTC epoch seconds. Exit 0 closed, 1 findings, 2 invalid. No package installation or device access. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
