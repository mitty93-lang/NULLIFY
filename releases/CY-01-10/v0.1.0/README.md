# NULLIFY VM Isolation Configuration Review v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-01-10. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
Export a domain XML through an authorized libvirt workflow, e.g. `virsh dumpxml VMNAME > domain.xml`. Run `python vmreview.py domain.xml`. Exit 0 no policy findings, 1 review, 2 incomplete/error.

## Scope and threat model
Reviews declared libvirt domain XML for non-loopback graphics bindings, writable shared filesystems, passthrough, bridge/direct networking and disabled security labels. These are policy-review prompts, not verified vulnerabilities. No runtime or hypervisor isolation certification; host configuration and inherited defaults require separate evidence.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://www.libvirt.org/formatdomain
- https://longtable-a5b628e84c-665382-hub.deed.page/

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
