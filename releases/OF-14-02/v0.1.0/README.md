# BriefRoute v0.1.0

Route saved security intelligence briefs to the team responsible for each monitored topic. BriefRoute checks freshness and counts source families rather than URLs, so a provider notice and its repost do not count as independent corroboration. An owner-approved watch policy supplies the topics, deadlines and source family mapping. Classification only reflects those declared inputs.

Run `python BriefRoute.py watch.json accepted.json` under Python 3.10+. Use held.json to see a stale brief, two aliases from one source family and an unclassified source. The examples are fictional. Provide corrected source attribution or updated evidence and rerun. Exit 0 no held monitored briefs, 1 at least one held monitored brief, 2 invalid input. Off-watch briefs are explicitly excluded. Run `python workflow.py` from the extracted archive.

Initial offline analyst triage for OF-14-02. It does not retrieve feeds, assess threat claims independently, contact teams or provide managed services. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
