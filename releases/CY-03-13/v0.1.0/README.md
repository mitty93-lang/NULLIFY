# ProfileGauge v0.1.0

## About
Compare a redacted Windows wireless profile with your organization's approved settings before distributing it. Help-desk or endpoint teams can see changes to connection mode, authentication, encryption, 802.1X and transition settings without exposing the SSID or scanning nearby networks. The policy is supplied by your organization; the example is a parameter-matching fixture, not a recommended security baseline.

## Quick start
Unzip and run `python profilegauge.py policy.json example.xml` with Python 3.9+. The included fixture matches the example policy. A setting difference exits 1; malformed or unsupported input exits 2. Use `python tests.py` to verify the ZIP.

## Input and scope
Use a UTF-8 Windows WLAN profile XML export with shared key and credential elements removed before giving it to the tool. The policy requires lists of approved authentication, encryption and connectionMode values and explicit useOneX and transitionMode booleans. A missing optional XML field is reported as unobserved, never silently assigned a default. The tool does not parse EAP trust policy, connect to an access point, check current wireless behavior or modify the profile.

Schema reference: [Microsoft WLAN authEncryption documentation](https://learn.microsoft.com/en-us/windows/win32/nativewifi/wlan-profileschema-authencryption-security-element). The example is an original minimal fixture for these fields, not a deployable profile.

## Attribution
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE for the NULLIFY terms.
