# FunctionSentry v0.1.0 | NULLIFY

**Catalogue: CY-10-12, Serverless security.**

## About

FunctionSentry helps cloud operations teams check exported AWS Lambda configurations before deployment or during change review. It compares a saved inventory against the team's approved runtimes, retirement dates, memory and timeout settings, and optional readiness checks. The open source makes that screening repeatable and auditable without granting the tool credentials or access to a cloud account.

## Quick start

Use Python 3.10 or newer. From the extracted package:
```sh
python function_sentry.py example-export.json example-policy.json --as-of 2026-12-13
python function_sentry.py example-export.json example-policy.json --as-of 2026-12-13 --format csv
python -m unittest -q
```
The example returns one pass, one policy failure, and one record with missing evidence. JSON includes the results and input checksums; CSV emits rows on stdout, with checksums and the summary on stderr. Exit 0 means every included function passed and the input contains no continuation marker. Exit 1 means a policy failure, missing evidence, an empty export or a continuation marker. Exit 2 means invalid input.

## Use a real export

Supply a saved `ListFunctions` response under `Functions` or one saved `GetFunctionConfiguration` response. Function ARN and version identify each record. Identical evaluated fields for an identity deduplicate; conflicting exports fail closed. Collect full configuration evidence for update status if the user policy requires it. A pagination token means the snapshot is incomplete; the token itself is never printed.

Set runtime dates in your own policy. The supplied dates illustrate an internal deadline; they are not AWS end-of-support dates. An expiry day is inclusive. Container-image checks apply your permission to use the package type; the tool does not inspect images. Optional checks inspect configured tracing, explicit KMS key and VPC declarations, and update status. These declarations do not prove key health, network isolation or actual tracing. Environment values and role details are not copied to the report. The tool does not connect to AWS, inspect source code or change any setting.

Primary references: [AWS Lambda FunctionConfiguration](https://docs.aws.amazon.com/lambda/latest/api/API_FunctionConfiguration.html), [ListFunctions](https://docs.aws.amazon.com/lambda/latest/api/API_ListFunctions.html), and [GetFunctionConfiguration](https://docs.aws.amazon.com/lambda/latest/api/API_GetFunctionConfiguration.html).

Created by **Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**.
