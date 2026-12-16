# AgentEnvelope v0.1.0

Before approving a new AI agent deployment, compare an independently approved tool-access matrix with a saved inventory of observed permissions. Checks compare exact agent, tool, action and resource identifiers; the report routes changed owners, undeclared agents, new or missing access, and weaker approval requirements to the approved owner. A stronger approval requirement is reported as informational.

Run `python AgentEnvelope.py approved.json accepted.json` with Python 3.10+. Use held.json to see missing expected access, unapproved resource access and a removed publish approval. The examples use fictional deployment inventory, not credentials. Correct the source policy through normal approval, export it again and rerun. Exit 0 clear, 1 review, 2 invalid input. Translate nested policy and wildcard grants into supported exact resources before reviewing. This is saved-policy evidence, not runtime enforcement or proof that observed configuration matches actual provider behavior.

Run `python workflow.py` from clean extraction. Initial OF-18-01 coverage. No agent execution, changes or network. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
