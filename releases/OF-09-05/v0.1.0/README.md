# RunnerBoundary

Review saved CI runner/registry assignments against approved deployment policy. `python runner_boundary.py review.json` reports unauthorized runner-to-registry bindings, missing controls, and duplicate identifiers. It also identifies runner assignments missing coverage. The tool does not contact registries or execute builds. Use opaque labels and no credentials. `python workflow.py` provides the exact schema and working demonstrations. Exit 0 clear, 1 findings, 2 invalid. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
