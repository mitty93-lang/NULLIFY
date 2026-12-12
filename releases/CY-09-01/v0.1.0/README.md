# NULLIFY npm Lockfile SBOM Exporter v0.1.0

CY-09-01: Export inventoried npm package slots from a local `package-lock.json` or `npm-shrinkwrap.json` (lockfile format v2 or v3) to CycloneDX 1.5 JSON. The tool preserves scoped package names and duplicate versions installed in separate slots, creates stable per-slot identifiers, and decodes supported SHA-256, SHA-384 and SHA-512 lockfile integrity values. It does not contact registries, run npm, read installed files, or disclose resolved registry URLs. Package names and versions remain in the report.

```
python lock_sbom.py example-lock.json > inventory.cdx.json
python -m unittest -v
```

Requires Python 3.10 or later. Standard library only. Exit 0 emits an inventory; exit 2 rejects invalid input. The metadata counts skipped links, workspaces, and entries without supported npm names and concrete versions. This release does not reconstruct dependency edges or verify the contents of package archives. Recorded hashes describe the lockfile's declarations.

References: [npm lockfile format](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json/) and [CycloneDX 1.5 JSON reference](https://cyclonedx.org/docs/1.5/json/). The included lockfile is a synthetic example.

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC. Engineering assistance: Clueweld (ChatGPT).
