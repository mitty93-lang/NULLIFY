# CustodyTimeline v0.1.0

During a digital-asset incident, records such as an exported incident log or signed case note may move from the custodian to a reviewer. Check the recorded seal, offer and acknowledgment against an independently approved evidence register before closing the handoff.

Run `python CustodyTimeline.py baseline.json accepted.json` with Python 3.10+. The examples are fictional, use opaque IDs and dummy hashes, and contain no wallet or transaction information. Use held.json to see the hold after an offered record references the wrong digest. Resolve gaps through your custody process and retest from a complete corrected export, retaining prior records. Events must be chronological UTC, with unique IDs. Exit 0 ready, 1 hold, 2 invalid evidence. Run `python workflow.py` from the extracted archive.

Initial offline chronology and evidence handoff for OF-24-04. Does not read the underlying evidence, validate signatures, access wallets, transfer assets or contact parties. Digest comparison checks reported values, and does not prove custody or forensic integrity. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
