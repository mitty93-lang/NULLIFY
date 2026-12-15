# GuardrailTree

Compare a saved landing-zone hierarchy against approved boolean requirements. `python guardrail_tree.py export.json` walks parent-to-child inheritance and names the origin of each effective value. A local explicit false stays false; absent values inherit. `python workflow.py` demonstrates valid and invalid exported topology. This is a declared hierarchy model, not a cloud-provider policy emulator. It never calls provider APIs or changes anything. Python 3.10+. Exit 0 conforming, 1 gaps, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
