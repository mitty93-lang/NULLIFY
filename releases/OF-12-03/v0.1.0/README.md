# ScoreGuard

Review one proposed detection rule release using saved, paired yes/no alert outcomes against approved case labels. Run `python score_guard.py evidence.json` or `python workflow.py` for exact schema and positive/negative CLI examples. Require both positive and negative labels, explicit minimum precision/recall in basis points, and a maximum count of previously detected positives lost. No input payloads, rule execution or automatic tuning. Python 3.10+. Exit 0 accepted, 1 held, 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
