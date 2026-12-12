# NULLIFY Keycloak Realm Policy Gate v0.1.0

CY-05-01: Check a local customer identity realm export against explicit settings. The gate requires TLS for all requests as declared by `sslRequired=all`, enables no settings itself, and checks declared email verification, brute-force protection, and the selected registration mode. It reports missing, invalid, and mismatched values as separate outcomes.

```
python realm_gate.py example-realm.json
python realm_gate.py exported-realm.json --registration open
python -m unittest -v
```

Python 3.10+, standard library. Supply a Keycloak realm JSON object or an array of realm JSON objects. Default registration policy is closed; select open for approved customer self-registration. Both profiles require email verification, brute-force protection, and `sslRequired=all`. Exit 0 passes policy, exit 1 reports a policy failure, and exit 2 rejects an invalid export. The report omits realm names and exported values. It checks what is declared in the file, without inferring live TLS, MFA, email delivery, or lockout efficacy.

[Keycloak RealmRepresentation reference](https://www.keycloak.org/docs-api/latest/javadocs/org/keycloak/representations/idm/RealmRepresentation.html). The example is fictional and contains no customer data.

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
