# RetainerReadiness v0.1.0

Check whether incident response retainer coverage is active, response capacity remains, and a recorded tabletop acknowledged the contracted route on time. The report separates contract validity, prepaid usage, and exercised owner routes. A one-second delay past an approved window is held.

Run `python RetainerReadiness.py contract.json accepted.json` with Python 3.10+. Use held.json to see insufficient minutes and a missed acknowledgment. All examples are fictional. Record the authorized term, remaining-time floor, owners and approved channels independently from billing and drill evidence. UTC timestamps use whole seconds. End of term is exclusive. Exit 0 ready, 1 hold, 2 invalid records. Run `python workflow.py` from clean extraction.

Initial CY-20-07 offline preparedness review only; no activation, contract interpretation, live response, provider contact or purchase. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
