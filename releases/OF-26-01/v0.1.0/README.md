# EventBridgeMap

Convert saved cross-vendor control-status exports to an approved common schema. Run `python event_bridge_map.py mapping.json records.json`. A mapping declares a unique source ID, schema revision, owner, field names and enumerated value translations. The converter emits only canonical fields listed in the contract, rejects missing inputs, and never emits unknown columns. See `python workflow.py` for exact examples. Exits 0 complete, 1 held records, 2 invalid contract. Python 3.10+. No listeners or external connections.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
