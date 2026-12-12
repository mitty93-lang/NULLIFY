# NULLIFY Firmware Evidence Check — v0.1.1

Pilot deliverable for CY-01-01 (firmware integrity and UEFI security) and supporting evidence for OF-01-01 (firmware integrity assessment). Python 3.11+, standard library only; offline, read-only, no account or key required. No automatic firmware acquisition, hardware writes or network requests.

## Use
1. Acquire an authorized firmware image using a trusted platform-specific procedure. Preserve acquisition metadata and chain of custody.
2. Obtain a known-good image or verified digest for the exact hardware revision and firmware version through an independently authenticated supplier or trusted baseline process. Preserve the manifest independently from the assessed host. Do not create a trust baseline from the suspect image.
3. Create `manifest.json` with the following structure (replace the placeholder with the verified lowercase SHA-256 digest):
   `{"schema":"nullify-fw-v1","images":{"platform-version":"<64 lowercase hex characters>"}}`
4. Run `python fwcheck.py manifest.json platform-version acquired.bin`. Exit 0 = byte-level match; 1 = mismatch; 2 = missing or invalid evidence. Preserve the JSON result alongside acquisition metadata.
5. For mismatches, retain evidence, verify acquisition scope and platform version, escalate to authorized platform security specialists, and follow vendor recovery guidance. Never flash automatically.

## Threat model and boundaries
Detects byte-level differences from the trusted baseline. A match does not establish platform integrity: a compromised acquisition environment, tampered baseline, omitted flash regions, dynamic NVRAM, or other devices can invalidate the inference. Comparing an OEM update capsule directly to a full flash dump is not generally valid. The tool does not authenticate manifests, collect images, assess Secure Boot, detect every implant, perform remote attestation, or recover firmware. Use independent authenticated evidence and platform-appropriate controls.

## Assessment workflow (OF-01-01 supporting template)
Record asset identifier, model, board revision, firmware version, acquisition date/method/scope, baseline provenance, acquisition operator, manifest digest, image digest, result, trust exceptions, assigned owner and remediation/retest plan. Record unknowns explicitly. Do not put serial numbers or actual firmware images in public releases.

## Build and verification
No build or runtime dependencies beyond Python 3.11+. From the source directory run `python -m unittest discover -s tests -v`. Verify `SHA256SUMS` with `sha256sum -c SHA256SUMS` or equivalent. Synthetic fixture tests only; no physical firmware qualification performed.

## Research
- NIST SP 800-193, Platform Firmware Resiliency Guidelines: https://csrc.nist.gov/pubs/sp/800/193/final — protect, detect, recover; this component contributes to detection evidence only.
- CHIPSEC documentation: https://chipsec.github.io/ — complementary platform assessment; no CHIPSEC code included.
- RIVERS Long Table: https://longtable-a5b628e84c-665382-hub.deed.page/ — workflow organized around context, research, implementation, verification, release, and continuity; site retrieval did not succeed in this run.



## Attribution and licensing

NULLIFY | Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

This new version uses [NULLIFY Attribution License 1.0](LICENSE), a signature-free AAL adaptation. The CLI displays mandatory attribution on stderr at every invocation, including help. JSON stdout remains machine-readable. Earlier MIT-covered portions retain their historical permissions and notice (LICENSE-LEGACY-MIT); this new combined version carries the attribution license. No signature or key is required. Automated implementation assistance: ChatGPT, using RIVERS, ATHOS, KAIROS and ALETHEIA.

Run `python package.py` to build the deterministic ZIP.
