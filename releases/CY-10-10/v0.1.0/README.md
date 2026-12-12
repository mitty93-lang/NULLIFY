# NULLIFY Kubernetes Deployment Policy Gate v0.1.0 (CY-10-10)

Enforce a defined Linux pod security baseline on saved Kubernetes JSON before deployment. A CI stage can run this program and continue only when it returns 0. The gate checks Pods, Deployments, DaemonSets, StatefulSets, Jobs, CronJobs, and v1 List collections of those workloads. It does not contact a cluster or deploy anything.

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC** • [NULLIFY](https://github.com/mitty93-lang/NULLIFY)

Python 3.10 and later; no external dependencies.

```
python pod_gate.py example.json
python -m unittest -v
```

Pass one or more JSON workload exports. The gate rejects host namespaces, hostPath volumes, host ports, privileged containers, escalation, effective root settings, non-RuntimeDefault seccomp, and missing drop-all capabilities or disallowed additions. It checks regular, init and ephemeral containers and respects pod defaults for user and seccomp settings. It implements the documented NULLIFY rule set, which draws on selected [Kubernetes Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) controls. It is not a full Kubernetes schema validator or a replacement for cluster-side admission policy. Unsupported workload kinds and Windows pods fail as invalid input rather than passing silently.

Exit 0: gate passed. Exit 1: a policy violation blocked the gate. Exit 2: invalid or unsupported input. The JSON report goes to stdout; attribution and errors go to stderr.
