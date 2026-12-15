# PatchQueue

Turn a manually approved set of dependency maintenance obligations into an owner queue. `python patch_queue.py review.json` compares exact inventory versions, due dates and independently approved exception records. There is no version guessing: each task expects one exact approved version. A zero exit means no outstanding non-excepted obligations, not absence of vulnerabilities. No network, scanning, fetching or installation. Python 3.10+. `python workflow.py` supplies executable examples. Exit 1 holds and 2 invalid.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
