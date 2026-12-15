# LotHandoff

Check saved incoming semiconductor lot records against an approved chain of custody. `python lot_handoff.py lots.json` reconciles split quantities and material identifiers while preserving holds downstream. `python workflow.py` provides isolated examples. An acceptable record does not prove the physical material is genuine. Input has opaque supplier records, no equipment access. Exit 0 clear, 1 holds, 2 invalid. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
