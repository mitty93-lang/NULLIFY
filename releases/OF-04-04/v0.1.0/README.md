# GrantOrigins v0.1.0

Review a saved entitlement export without accessing an identity provider. GrantOrigins compares effective grants with an independently approved per-account baseline, explains whether a grant is direct or comes from a flat group, and directs excess and stale-account findings to each record's owner. A missing baseline or last-use value is an evidence gap, not proof of excess or inactivity.

Run `python GrantOrigins.py baseline.json accepted.json` with Python 3.10+. The supplied examples are fictional, with opaque account and permission IDs. Use held.json to see excess edit access inherited from an obsolete group and a stale account. A separate account without an approved baseline is held for review. Correct the underlying configuration only through existing authorization, gather a new export and rerun. Exit 0 ready, 1 review, 2 invalid input. The input model is direct and flat-group grants only; normalize nested or conditional policies separately before use. The declared export label links datasets but is not a cryptographic signature.

Run `python workflow.py` from the extracted package. Initial OF-04-04 functionality. No account changes or credential collection. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
