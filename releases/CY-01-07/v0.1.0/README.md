# NULLIFY BMC Management Protocol Review v0.1.0

Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY

Catalogue: CY-01-07. Free source-available, attribution required. Python 3.10+ standard library; Windows/Linux/macOS for supported inputs.

## Purpose and usage
Export the ManagerNetworkProtocol resource using your authorized management workflow, then run `python bmcprotocol.py networkprotocol.json`. Example minimal JSON: `{"HTTPS":{"ProtocolEnabled":true},"HTTP":{"ProtocolEnabled":false}}`. Missing/null protocol states are unknown. Exit codes 0 no policy findings, 1 review findings, 2 incomplete/error.

## Scope and threat model
Offline assessment of user-provided Redfish ManagerNetworkProtocol exports. Conservative review findings are not confirmed vulnerabilities. Vendor-specific semantics can differ; missing properties are not assumed disabled. No connection to BMCs, credential use, live scanning, or changes.
Treat input as untrusted evidence; use only files you are authorized to inspect. Local JSON output may contain sensitive local file names or policy results; do not publish it without review. No network requests, exploitation, or configuration changes.

## FAQ
**Does this modify systems?** No, except a user-directed baseline file written by snapshot mode where applicable. **Does a clean result certify security?** No; this tool assesses only supplied evidence.

## Qualification and reproducibility
Run `python -m unittest -v test_tool` and `python package.py ../release.zip`. See TEST-RESULTS.txt and SHA256SUMS.

## References
- https://redfish.dmtf.org/schemas/DSP2046_2020.3.html
- https://servermanagementportal.ext.hpe.com/docs/redfishservices/ilos/ilo5/ilo5_303/ilo5_manager_resourcedefns303
- https://longtable-a5b628e84c-665382-hub.deed.page/

## Attribution and provenance
Adam Joseph Rivers — CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/NULLIFY
Development assistance: ChatGPT; RIVERS Long Table, KAIROS, ATHOS, ALETHEIA. License: see LICENSE (custom, no OSI approval claimed).
