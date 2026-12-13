# NULLIFY Crosswalk Delta v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-16-10, Control mapping and regulatory intelligence.

## About

An approved mapping from a requirement to an internal control can disappear or become less direct when a framework or control inventory is reissued. Crosswalk Delta compares two revisions and creates an offline review queue so security assurance teams and vCISOs can see what changed, which control was involved, and which evidence reference applies. Use it before adopting a revised control baseline, when a control retires, or when reviewing requirement and control mappings after an audit. The source, examples, and reproducible release let teams inspect the comparison logic and keep sensitive mappings on their own systems.

## Quick start

Download and extract the versioned release ZIP, then run with Python 3.10 or newer:

```sh
python crosswalk_delta.py before-example.json after-example.json
python crosswalk_delta.py before-example.json after-example.json --format csv > review.csv
python -m unittest discover -v
```

The example finds one requirement that lost a direct mapping and one new requirement with supporting mappings only. The JSON also reports a changed evidence reference, a removed requirement, and a new control.

## Input and reporting

Each JSON snapshot has `schema` set to `crosswalk-delta.input.v1`, the same opaque `framework` ID, and a distinct `revision` ID. Its `requirements` and `controls` arrays contain `id` and `title` records. `links` rows declare requirement and control IDs present in that snapshot, a `direct` or `supporting` relationship, and an opaque `evidence_ref` ID. A requirement/control pair can appear only once per snapshot. Normalize exports into this format before review; the package includes two full examples.

A snapshot's reported mapping state is `direct` if at least one direct link exists; otherwise `supporting_only` if a supporting link exists, or `unmapped`. Coverage drops and new requirements without a direct link flag review. The JSON also tracks titles, link endpoints and evidence references, and includes each input's SHA-256. CSV lists requirement coverage changes; use JSON when you need edge revisions or evidence references. Existing unresolved gaps with unchanged state remain counted in totals and are not new review items.

Exit 0 means the report was generated; exit 2 means invalid input. With `--require-no-regression`, exit 3 means the report was written and new review items exist. Limits: 32 MiB per input and 60,000 rows per array. The tool compares supplied, approved mappings without interpreting laws, asserting coverage sufficiency, or loading evidence documents. Use your own review process for final decisions.

Reference: [NIST OSCAL Control Mapping Model](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/mapping/). This tool uses a documented compact interchange schema, not OSCAL-native input. Original code and fictional samples. License: LicenseRef-NULLIFY-Attribution-1.0.
