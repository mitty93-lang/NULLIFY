# NULLIFY release process

Project creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Publisher: Synthicsoft Labs LLC. Automated engineering assistance: ChatGPT guided by RIVERS, ATHOS, KAIROS and ALETHEIA.

Each cycle publishes a tested, functional open-source software increment, complete source, metadata, license, tests, SBOM when applicable, and a downloadable reproducible ZIP. Preserve prior versions. Publish text files and compare local Git blob hashes to repository readback. For binary ZIP publication with the GitHub connector, encode the exact ZIP as base64, create a binary Git blob, verify its hash, create a tree based on the current head (use the actual base tree or supported commit reference), create a commit with that head as parent, and advance main by a non-forced fast-forward. Read the ZIP back by immutable commit and verify its blob hash. Never force-push or replace unrelated files. Update README and append a versioned catalogue manifest including the ZIP URL and SHA-256. Distinguish public repository visibility from anonymous access, search engine indexing, and tagged GitHub Releases. Preserve attribution and upstream licenses. Use only authorized defensive testing.

## Mandatory attribution gate (signature-free)

- Each new original software release uses the complete LICENSE-NULLIFY-ATTRIBUTION text as its release-specific LICENSE; identify it as LicenseRef-NULLIFY-Attribution-1.0 in SPDX headers, package metadata, SBOM and release records. Do not identify this custom adaptation as standard AAL or claim OSI approval.
- Include prominent source and documentation attribution, and implement and test launch-time credit to Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC, https://github.com/mitty93-lang/NULLIFY, in covered executables, including dependent launch paths. Use stderr for CLI attribution when stdout is machine-readable; use an appropriate visible surface for GUI tools.
- Verify inclusion of license and attribution inside the downloadable ZIP; use SHA-256 and repository blob integrity checks. No GPG signing, key provisioning, external signing service or user interaction for signing is required.
- Reissue the historical MIT pilots in new compliant versions without altering immutable earlier releases or revoking previously granted permissions. Preserve upstream terms and notices.
- Resolve ordinary engineering and publication issues autonomously using available authorized tooling. Continue the hourly functional software publication workflow; do not block on signatures or substitute documents for software.
