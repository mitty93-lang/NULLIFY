# BaselineRollout

Gate successive endpoint hardening waves from approved targets, signed-off exception references, and saved check results. `python baseline_rollout.py plan.json` takes the schema demonstrated in `workflow.py`. Each endpoint/control pair requires a passing outcome or a nonexpired approved exception for a recorded failure. Missing evidence always holds. Run `python workflow.py` and `python tests.py` with Python 3.10+. Exits: 0 ready, 1 hold, 2 invalid. Offline only; never contacts endpoints, modifies controls, or validates signatures. Use opaque IDs.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
