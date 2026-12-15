# ZoneRegister

Check approved OT network-zone inventory and maintenance restrictions against a saved authorized export. `python zone_register.py review.json` flags missed controls, changed zone and absent records without scanning, contacting or modifying assets. `python workflow.py` provides JSON schema examples. Keep IDs opaque; do not supply addresses or configurations. Python 3.10+. Exit 0 reconciled, 1 findings, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
