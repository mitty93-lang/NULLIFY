# NULLIFY Web Asset Integrity Lock v0.1.0

## About

This tool publishes an integrity lock and browser-ready HTML tags for explicitly approved checkout-page scripts and styles. Web engineers can check that the files reaching a staging folder are still the exact versions a reviewer approved. It fits payment-page integrity, client-side protection and release engineering. Publishing the source makes the approval list, hashing and deployment check independently reproducible without sending checkout assets to a hosted scanner.

## Quick start

Extract the ZIP. Use Python 3.11 or newer:

```sh
python sri_lock.py build manifest.json --root . > demo-lock.json
python sri_lock.py render demo-lock.json > demo-tags.html
python sri_lock.py verify demo-lock.json --root .
```

The example pins one stylesheet and one deferred script. Verification reports two matches. Use the generated tags where those assets are referenced in your page, then exercise the page with the final deployment configuration. Keep the approved lock in reviewed version control; regenerate it only when approving new asset bytes.

## Reference

The manifest declares schema version 1, SHA-384 or SHA-512, and ordered asset records with `path` within the approved local root, a plain deployment `url`, and `kind` (`script`, `module`, or `style`). Use site-absolute paths like `/assets/checkout.js`, or lowercase DNS HTTPS URLs without credentials, ports, query strings or fragments. Absolute HTTPS tags request anonymous CORS, so the serving origin must send compatible CORS headers. The tool preserves manifest order and rejects nonregular or symlinked asset paths. It accepts up to 512 asset records, 32 MiB per file, and 256 MiB total.

Run `verify` against the staged assets using the reviewed lock. Exit 0 means matches; exit 3 means changed or missing files; exit 2 means invalid input or an unreadable asset. The tool checks supplied bytes, not the content a live server delivers, whether the asset is trustworthy, or scripts outside the manifest. Subresources loaded later by a listed file are not automatically pinned. See the [W3C SRI specification](https://www.w3.org/TR/sri/) for browser behavior.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. LicenseRef-NULLIFY-Attribution-1.0. See LICENSE, NOTICE and TEST-RESULTS.
