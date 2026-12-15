# PlaneSeparation

Check management-plane separation in a saved abstract connectivity model. `python plane_separation.py design.json` evaluates each declared allowed or forbidden source/sink pair across directed edges, including multiple hops. It emits only required check labels and statuses, never routes or network data. `python workflow.py` demonstrates the exact schema. This tool does not query devices; an acceptable model does not prove deployment matches. Exit 0 clear, 1 policy holds, 2 invalid. Python 3.10+.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
