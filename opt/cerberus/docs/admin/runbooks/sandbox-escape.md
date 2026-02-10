# Runbook: Challenge Sandbox Escape

## Trigger
- Alert for container breakout indicators
- Host filesystem or privileged syscall anomaly

## Immediate Containment
1. Isolate affected node from cluster network.
2. Stop all challenge workloads on node.
3. Revoke active challenge access tokens.
4. Snapshot forensic evidence (logs, container metadata).

## Eradication
- Rebuild compromised node from trusted image.
- Rotate orchestrator and registry credentials.
- Re-deploy challenge workloads with tightened seccomp/apparmor.

## Recovery
- Re-enable workloads incrementally.
- Monitor syscall/event anomaly dashboard for 24h.
