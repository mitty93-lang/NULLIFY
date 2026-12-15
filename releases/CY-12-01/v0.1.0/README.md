# ReceiptJoin

Compare saved receipt exports from two defender-operated event sources. Run `python receipt_join.py batch.json` (Python 3.10+). Use an opaque stable receipt ID shared by both sources, timestamps in UTC epoch seconds and one classification label. The tool returns matched, missing, late and classification-conflict evidence, without processing event payloads. `python workflow.py` shows the exact input and a failing case. Exit 0 matched, 1 holds, 2 invalid. No service calls, log collection or account access.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
