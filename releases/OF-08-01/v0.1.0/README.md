# ControlTrace

Run `python control_trace.py design.json` to check that each required control at a declared application boundary has acceptance receipts. Multiple passed receipts can be required. Any explicit failure holds that boundary/control. Use opaque identifiers only; no apps are examined or executed. `python workflow.py` demonstrates the exact file format. Python 3.10+, exit 0 clear, 1 work outstanding, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
