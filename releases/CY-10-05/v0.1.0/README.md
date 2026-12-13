# PodPreflight v0.1.0

Find risky container settings in local Kubernetes workload files before a
review. PodPreflight reads JSON and identifies selected host namespace and
host volume use, privilege, root execution policy, and capabilities gaps.
It never connects to a cluster or applies a manifest.

**Catalogue:** CY-10-05 — Kubernetes and container security  
**Created by:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Quick start

Requires Python 3.11 or later. Extract the ZIP and run:

    python pod_preflight.py example.json

The example reports host networking and exits 1. Add --report-only for
exit 0 on valid input even with findings, or use - as filename for stdin.
Invalid or unsupported input exits 2. Input is JSON, not YAML.

## Checks and use

Process a Pod, a List, or a Deployment, StatefulSet, DaemonSet, Job,
ReplicaSet, or CronJob containing a pod template. The report identifies
host network, PID and IPC sharing, hostPath, privileged containers, absent
or enabled privilege escalation, non-root not set true and capabilities
not explicitly dropping ALL. It checks regular, init and ephemeral
containers, and accounts for inherited pod runAsNonRoot. Limits are
16 MB, 10,000 workloads and 1,000 entries per container list.

Use it during manifest reviews or as a local preflight gate. The checks
are a subset inspired by the [Kubernetes Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/),
not a substitute for full admission policy, cluster validation or runtime
verification. Public code makes each check reproducible. Run
`python tests.py`, verify SHA256SUMS and see LICENSE and NOTICE.
