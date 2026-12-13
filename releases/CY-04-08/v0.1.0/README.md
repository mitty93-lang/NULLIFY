# NULLIFY Workload Identity Inventory v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Catalogue objective CY-04-08.

## About

When a workload starts, Kubernetes can make service-account credentials available automatically or through a token projection configured on the workload. This tool turns existing cluster exports into an inventory and review queue. Platform engineers can find pods using the default account, missing a named owner, or declaring a token audience that conflicts with policy. Identity and cloud-security teams can use the queue to prioritize review before a cluster migration or rollout. Publishing the source and fixtures lets teams check the rules, reproduce the report, or adapt the tool without sending the inventory to an external service.

## Quick start

Extract the release ZIP, then run with Python 3.10 or newer:

```sh
python workload_inventory.py pods.json accounts.json policy.json
python workload_inventory.py pods.json accounts.json policy.json --format csv > review.csv
```

The sample inventories four pods, two projected token sources, and two pods needing review. The gateway's named audience is allowed; the report pod uses default automatic mounting and declares an audience outside policy.

## Reference

Provide two authorized, complete core/v1 exports from one cluster: PodList and ServiceAccountList. Use consistent namespace scope and snapshot time; paginated partial lists are rejected. The third file maps each namespace and service account to an owner, a Boolean `allow_automount`, and `allowed_audiences`; see the example. An empty audience list permits none of the explicitly declared audiences.

The tool reports the effective **configured** automatic mount setting, using the Pod setting first, ServiceAccount next, then the Kubernetes default where the account was found. When the account is absent and the Pod does not specify a setting, the result is unknown. It reports token projections separately, including their volume, declared audience and expiration. A projected volume with the conventional automatic-injection shape is labeled as such rather than assumed to prove its origin. An implicit audience on a separate user-style projection is a review item because the cluster's default audience is not in the export.

JSON contains the full inventory, issue codes, and SHA-256 digests of the input files. CSV emits only pods requiring review. Exit 0 means the report was written, exit 2 means input or formatting errors, and exit 3 with `--require-clear` means the report was written and contains review items. No credential content, file paths from the exports, container environment values, or volumes' token bytes are included in the output. Treat inventory identifiers as sensitive when appropriate. If an export exceeds 16 MiB or 50,000 entries, run on independent authorized namespace exports; preserve complete pod and account evidence per run.

The tool does not connect to a cluster, read secrets, interpret RBAC grants, prove an actual volume mount, verify credentials, or change workload settings. Use the review as a starting point, not as proof of token issuance. Source, tests and fixtures are included under LicenseRef-NULLIFY-Attribution-1.0. See [Kubernetes service account configuration](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/) and [projected volumes](https://kubernetes.io/docs/concepts/storage/projected-volumes/).
